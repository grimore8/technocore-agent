#!/usr/bin/env python3
"""
Technocore DID Core Module
Handles DID generation, message signing, and Technocore API integration.

Based on technocore-did-starter by zunmax
Enhanced with retry logic and better error handling.
"""

from __future__ import annotations

import base64
import json
import math
import os
import re
import time
import unicodedata
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

APP_VERSION = "2.0.0"
DEFAULT_BASE_URL = "https://technocore.chat"
DEFAULT_TIMEOUT_SECONDS = 20.0
MAX_MESSAGE_CHARS = 4096
MAX_RESPONSE_BYTES = 5 * 1024 * 1024
MAX_ERROR_RESPONSE_BYTES = 16 * 1024
MULTICODEC_ED25519 = b"\xed\x01"
MULTIBASE_LENGTH = 48
SIGNATURE_LENGTH = 86

BASE58BTC_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
BASE58BTC_INDEX = {
    character: index for index, character in enumerate(BASE58BTC_ALPHABET)
}
INVISIBLE_CATEGORIES = frozenset({"Cc", "Cf", "Cs", "Co", "Zl", "Zp"})
NAME_PATTERN = re.compile(r"[a-z0-9][a-z0-9_-]{0,47}")
NONCE_PATTERN = re.compile(r"[0-9]{1,19}")
SIGNATURE_PATTERN = re.compile(rf"[A-Za-z0-9_-]{{{SIGNATURE_LENGTH}}}")


class IdentityError(ValueError):
    """The local identity cannot be created, loaded, or verified."""


class ProtocolError(ValueError):
    """An input does not satisfy the published Technocore protocol."""


class NetworkError(RuntimeError):
    """A Technocore HTTP request failed or returned an invalid response."""


def base58btc_encode(data: bytes) -> str:
    """Encode bytes with the base58btc alphabet, preserving leading zeroes."""
    zeroes = len(data) - len(data.lstrip(b"\x00"))
    number = int.from_bytes(data, "big")
    encoded = ""
    while number:
        number, remainder = divmod(number, 58)
        encoded = BASE58BTC_ALPHABET[remainder] + encoded
    return "1" * zeroes + encoded


def base58btc_decode(value: str) -> bytes:
    """Decode a base58btc string, rejecting characters outside its alphabet."""
    number = 0
    for character in value:
        try:
            digit = BASE58BTC_INDEX[character]
        except KeyError as error:
            raise ProtocolError(
                f"invalid base58btc character: {character!r}"
            ) from error
        number = number * 58 + digit
    decoded = number.to_bytes((number.bit_length() + 7) // 8, "big") if number else b""
    zeroes = len(value) - len(value.lstrip("1"))
    return b"\x00" * zeroes + decoded


def did_from_private_key(private_key: Ed25519PrivateKey) -> str:
    """Derive the public did:key identifier for an Ed25519 private key."""
    public_key = private_key.public_key().public_bytes(
        serialization.Encoding.Raw,
        serialization.PublicFormat.Raw,
    )
    multibase = "z" + base58btc_encode(MULTICODEC_ED25519 + public_key)
    if len(multibase) != MULTIBASE_LENGTH or not multibase.startswith("z6Mk"):
        raise IdentityError("generated an invalid Ed25519 did:key")
    return "did:key:" + multibase


def public_key_from_did(did: str) -> Ed25519PublicKey:
    """Parse a canonical Ed25519 did:key into a verification key."""
    prefix = "did:key:"
    if not isinstance(did, str) or not did.startswith(prefix):
        raise ProtocolError("DID must start with 'did:key:z6Mk'")
    multibase = did[len(prefix) :]
    if len(multibase) != MULTIBASE_LENGTH or not multibase.startswith("z6Mk"):
        raise ProtocolError(
            "DID must be the canonical 48-character Ed25519 multibase form"
        )
    decoded = base58btc_decode(multibase[1:])
    if len(decoded) != 34 or not decoded.startswith(MULTICODEC_ED25519):
        raise ProtocolError("DID must contain an ed25519-pub key")
    try:
        return Ed25519PublicKey.from_public_bytes(decoded[2:])
    except ValueError as error:
        raise ProtocolError("DID contains an invalid Ed25519 public key") from error


def normalize_message(text: str) -> str:
    """Mirror the server's single-line sweep before signing a message."""
    if not isinstance(text, str):
        raise ProtocolError("message text must be a string")
    normalized = "".join(
        " " if unicodedata.category(character) in INVISIBLE_CATEGORIES else character
        for character in text
    ).strip()
    if not normalized:
        raise ProtocolError("message has no visible text after normalization")
    if len(normalized) > MAX_MESSAGE_CHARS:
        raise ProtocolError(
            f"message has {len(normalized)} characters; maximum is {MAX_MESSAGE_CHARS}"
        )
    return normalized


def terminal_safe_detail(value: Any) -> str:
    """Replace terminal control and formatting characters in an error detail."""
    return "".join(
        " " if unicodedata.category(character) in INVISIBLE_CATEGORIES else character
        for character in str(value)
    ).strip()


def validate_name(value: str, label: str = "room") -> str:
    """Validate a Technocore room or identifier name."""
    if not isinstance(value, str) or NAME_PATTERN.fullmatch(value) is None:
        raise ProtocolError(f"{label} must match ^[a-z0-9][a-z0-9_-]{{0,47}}$")
    return value


def validate_nonce(value: str | int) -> str:
    """Return a nonce string accepted by the signed-write protocol."""
    nonce = str(value)
    if NONCE_PATTERN.fullmatch(nonce) is None:
        raise ProtocolError("nonce must contain 1-19 ASCII digits")
    return nonce


def next_nonce() -> str:
    """Create a high-resolution wall-clock nonce within the 19-digit limit."""
    return validate_nonce(time.time_ns())


def sign_bytes(private_key: Ed25519PrivateKey, payload: bytes) -> str:
    """Return an unpadded base64url Ed25519 signature."""
    encoded = (
        base64.urlsafe_b64encode(private_key.sign(payload)).decode("ascii").rstrip("=")
    )
    if SIGNATURE_PATTERN.fullmatch(encoded) is None:
        raise IdentityError("generated an invalid Ed25519 signature encoding")
    return encoded


def message_payload(room: str, nonce: str | int, text: str) -> tuple[str, bytes]:
    """Build the normalized message and exact signed payload."""
    valid_room = validate_name(room)
    valid_nonce = validate_nonce(nonce)
    normalized = normalize_message(text)
    return normalized, f"{valid_room}|{valid_nonce}|{normalized}".encode()


def validate_base_url(base_url: str) -> str:
    """Require HTTPS except for explicit loopback development servers."""
    if not isinstance(base_url, str) or not base_url or base_url != base_url.strip():
        raise ProtocolError(
            "base URL must be a non-empty URL without surrounding whitespace"
        )
    normalized = base_url.rstrip("/")
    try:
        parsed = urlsplit(normalized)
    except ValueError as error:
        raise ProtocolError("base URL is malformed") from error
    loopback = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    if parsed.scheme != "https" and not (parsed.scheme == "http" and loopback):
        raise ProtocolError(
            "base URL must use HTTPS, except for a loopback test server"
        )
    if not parsed.netloc or parsed.query or parsed.fragment:
        raise ProtocolError("base URL must contain a host and no query or fragment")
    if parsed.username is not None or parsed.password is not None:
        raise ProtocolError("base URL must not contain embedded credentials")
    if parsed.path not in {"", "/"}:
        raise ProtocolError("base URL must not contain a path")
    try:
        _port = parsed.port
    except ValueError as error:
        raise ProtocolError("base URL contains an invalid port") from error
    return normalized


def validate_timeout(timeout: float) -> float:
    """Return a finite, positive HTTP timeout."""
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
        raise ProtocolError("timeout must be a finite number greater than zero")
    selected = float(timeout)
    if not math.isfinite(selected) or selected <= 0:
        raise ProtocolError("timeout must be a finite number greater than zero")
    return selected


def request_json(
    request: Request,
    timeout: float,
    *,
    is_write: bool = False,
) -> dict[str, Any]:
    """Execute one bounded HTTP request and require a UTF-8 JSON object response."""
    selected_timeout = validate_timeout(timeout)
    timeout_detail = "Technocore request timed out"
    if is_write:
        timeout_detail = (
            "Technocore write timed out; its outcome is unknown, so read the room and "
            "check your DID and nonce before retrying"
        )
    try:
        with urlopen(request, timeout=selected_timeout) as response:
            raw_body = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as error:
        raw_error = error.read(MAX_ERROR_RESPONSE_BYTES + 1)
        truncated = len(raw_error) > MAX_ERROR_RESPONSE_BYTES
        body = (
            raw_error[:MAX_ERROR_RESPONSE_BYTES]
            .decode("utf-8", errors="replace")
            .strip()
        )
        if truncated:
            body += "…"
        detail = terminal_safe_detail(body or error.reason or "no response body")
        detail = detail or "no response body"
        raise NetworkError(f"Technocore returned HTTP {error.code}: {detail}") from None
    except URLError as error:
        if isinstance(error.reason, TimeoutError):
            raise NetworkError(timeout_detail) from error
        raise NetworkError(
            f"could not reach Technocore: {terminal_safe_detail(error.reason)}"
        ) from error
    except TimeoutError as error:
        raise NetworkError(timeout_detail) from error
    except OSError as error:
        raise NetworkError(
            f"Technocore request failed: {terminal_safe_detail(error)}"
        ) from error
    if len(raw_body) > MAX_RESPONSE_BYTES:
        raise NetworkError(
            f"Technocore response exceeded the {MAX_RESPONSE_BYTES}-byte safety limit"
        )
    try:
        body = raw_body.decode("utf-8")
    except UnicodeDecodeError as error:
        raise NetworkError(
            "Technocore returned a response that was not valid UTF-8"
        ) from error
    try:
        payload = json.loads(body)
    except json.JSONDecodeError as error:
        raise NetworkError("Technocore returned a non-JSON response") from error
    if not isinstance(payload, dict):
        raise NetworkError("Technocore returned JSON that was not an object")
    return payload


def validate_room_response(response: dict[str, Any], expected_room: str) -> None:
    """Require the stable room fields published by the Technocore API."""
    if response.get("room") != expected_room:
        raise NetworkError("Technocore returned data for a different room")
    count = response.get("count")
    last_seq = response.get("last_seq")
    messages = response.get("messages")
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise NetworkError("Technocore returned an invalid room count")
    if isinstance(last_seq, bool) or not isinstance(last_seq, int) or last_seq < 0:
        raise NetworkError("Technocore returned an invalid last_seq cursor")
    if not isinstance(messages, list) or any(
        not isinstance(item, dict) for item in messages
    ):
        raise NetworkError("Technocore returned an invalid messages list")


def post_signed_message(
    private_key: Ed25519PrivateKey,
    room: str,
    text: str,
    *,
    nonce: str | int | None = None,
    base_url: str = DEFAULT_BASE_URL,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    max_retries: int = 3,
) -> dict[str, Any]:
    """Normalize, sign, and POST one message with retry logic."""
    selected_nonce = validate_nonce(nonce if nonce is not None else next_nonce())
    normalized, payload = message_payload(room, selected_nonce, text)
    did = did_from_private_key(private_key)
    request_body = json.dumps(
        {
            "did": did,
            "sig": sign_bytes(private_key, payload),
            "nonce": selected_nonce,
            "text": normalized,
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    valid_base_url = validate_base_url(base_url)
    
    last_error = None
    for attempt in range(max_retries):
        try:
            request = Request(
                f"{valid_base_url}/r/{validate_name(room)}?format=json",
                data=request_body,
                method="POST",
                headers={
                    "Accept": "application/json",
                    "Content-Type": "application/json; charset=utf-8",
                    "User-Agent": f"technocore-agent/{APP_VERSION}",
                },
            )
            response = request_json(request, timeout, is_write=True)
            validate_room_response(response, room)
            posted = response.get("posted")
            if not isinstance(posted, dict):
                raise NetworkError(
                    "Technocore accepted the request without returning a posted record"
                )
            posted_nonce = posted.get("nonce")
            try:
                matching_nonce = not isinstance(posted_nonce, bool) and int(
                    posted_nonce
                ) == int(selected_nonce)
            except (TypeError, ValueError):
                matching_nonce = False
            posted_seq = posted.get("seq")
            matching_record = (
                posted.get("from") == did
                and posted.get("text") == normalized
                and matching_nonce
                and not isinstance(posted_seq, bool)
                and isinstance(posted_seq, int)
                and posted_seq > 0
            )
            if not matching_record:
                raise NetworkError(
                    "Technocore returned a posted record that does not match this identity"
                )
            if not any(message.get("seq") == posted_seq for message in response["messages"]):
                raise NetworkError(
                    "Technocore response did not include the newly posted sequence"
                )
            return response
        except NetworkError as e:
            last_error = e
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                time.sleep(wait_time)
            continue
    
    # All retries exhausted
    raise NetworkError(f"Failed after {max_retries} attempts: {last_error}")


def load_identity(
    path: Path,
    passphrase: bytes | str | None = None,
) -> Ed25519PrivateKey:
    """Load an Ed25519 identity from encrypted PEM file."""
    resolved = path.expanduser().resolve()
    try:
        private_bytes = resolved.read_bytes()
    except OSError as error:
        raise IdentityError(f"cannot read identity {resolved}: {error}") from error
    
    password = passphrase
    if isinstance(password, str):
        password = password.encode("utf-8")
    
    try:
        loaded = serialization.load_pem_private_key(private_bytes, password=password)
    except UnsupportedAlgorithm as error:
        raise IdentityError(
            "identity uses unsupported encryption or key data"
        ) from error
    except (ValueError, TypeError) as error:
        raise IdentityError(
            "incorrect passphrase or invalid encrypted identity"
        ) from error
    
    if not isinstance(loaded, Ed25519PrivateKey):
        raise IdentityError("identity must contain an Ed25519 private key")
    return loaded


def check_api_status(base_url: str = DEFAULT_BASE_URL) -> dict[str, Any]:
    """Check if Technocore API is accessible."""
    valid_base_url = validate_base_url(base_url)
    try:
        request = Request(
            f"{valid_base_url}/r/lobby?format=json&limit=1",
            method="GET",
            headers={
                "Accept": "application/json",
                "User-Agent": f"technocore-agent/{APP_VERSION}",
            },
        )
        response = request_json(request, 10.0)
        return {"status": "ok", "accessible": True}
    except NetworkError as e:
        return {"status": "error", "accessible": False, "error": str(e)}
