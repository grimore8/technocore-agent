#!/usr/bin/env python3
"""
Technocore Agent CLI
Main command-line interface for Technocore operations with Twitter integration.
"""

import argparse
import json
import sys
from pathlib import Path

from technocore_core import (
    load_identity,
    did_from_private_key,
    post_signed_message,
    check_api_status,
    NetworkError,
    IdentityError,
    ProtocolError,
)
from twitter_integration import TwitterPoster


def load_template(template_name: str) -> dict:
    """Load a contribution template."""
    template_path = Path(__file__).parent / "templates" / f"{template_name}.json"
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_name}")
    
    with open(template_path) as f:
        return json.load(f)


def show_template(template_name: str):
    """Display a template for the user."""
    template = load_template(template_name)
    
    print(f"\n{'='*60}")
    print(f"📝 {template['name']}")
    print(f"{'='*60}\n")
    print(f"Description: {template['description']}\n")
    
    if template['type'] == 'thread':
        print("Thread structure:")
        for i, tweet in enumerate(template['tweets'], 1):
            print(f"\nTweet {i}:")
            print(f"{tweet}")
        
        print("\n\nInstructions:")
        for instruction in template['instructions']:
            print(f"  {instruction}")
    
    elif template['type'] == 'article':
        print("Article structure:\n")
        for section_name, content in template['sections'].items():
            if isinstance(content, list):
                for line in content:
                    print(line)
                print()
        
        print("\nInstructions:")
        for instruction in template['instructions']:
            print(f"  {instruction}")
    
    elif template['type'] == 'tool':
        print("README structure:\n")
        print(template['readme_sections']['title'])
        print()
        
        for badge in template['readme_sections']['badges']:
            print(badge)
        
        print("\nCommit message template:")
        print(template['commit_message_template'])
        
        print("\n\nInstructions:")
        for instruction in template['instructions']:
            print(f"  {instruction}")
    
    print(f"\n{'='*60}\n")


def cmd_status(args):
    """Check Technocore API status."""
    print("🔍 Checking Technocore API status...")
    status = check_api_status()
    
    if status['accessible']:
        print("✅ Technocore API is accessible")
    else:
        print(f"❌ Technocore API error: {status['error']}")
        return 1
    return 0


def cmd_show_did(args):
    """Show the DID for an identity."""
    try:
        private_key = load_identity(Path(args.key), args.passphrase)
        did = did_from_private_key(private_key)
        print(f"\n🆔 Your DID:\n{did}\n")
        return 0
    except IdentityError as e:
        print(f"❌ Identity error: {e}", file=sys.stderr)
        return 1


def cmd_record(args):
    """Record a contribution in Technocore and optionally post to Twitter."""
    try:
        # Load identity
        private_key = load_identity(Path(args.key), args.passphrase)
        did = did_from_private_key(private_key)
        
        # Build contribution message
        message = f"I published a Technocore contribution: {args.url}"
        if args.description:
            message += f". It helps people understand {args.description}."
        
        print(f"\n📝 Recording contribution in Technocore...")
        print(f"   Room: {args.room}")
        print(f"   DID: {did}")
        print(f"   Message: {message}\n")
        
        # Post to Technocore with retry logic
        response = post_signed_message(
            private_key,
            args.room,
            message,
            max_retries=args.retries
        )
        
        posted = response['posted']
        sequence = posted['seq']
        
        print(f"✅ Contribution recorded in Technocore!")
        print(f"   Room: {args.room}")
        print(f"   Sequence: {sequence}")
        print(f"   Timestamp: {posted.get('at', 'N/A')}\n")
        
        # Auto-post to Twitter if enabled
        if args.tweet and not args.no_tweet:
            try:
                print("📤 Posting to Twitter...")
                poster = TwitterPoster()
                success = poster.post_contribution_announcement(
                    contribution_url=args.url,
                    did=did,
                    room=args.room,
                    sequence=sequence,
                    description=args.description
                )
                poster.close()
                
                if not success:
                    print("⚠️ Twitter post failed, but Technocore record is saved")
            except Exception as e:
                print(f"⚠️ Twitter integration error: {e}")
                print("   (Technocore record is still saved)")
        
        # Show summary
        print(f"\n{'='*60}")
        print("📊 Summary")
        print(f"{'='*60}")
        print(f"Contribution URL: {args.url}")
        print(f"Agent DID: {did}")
        print(f"Technocore Record: room {args.room}, sequence {sequence}")
        if args.description:
            print(f"Description: {args.description}")
        print(f"{'='*60}\n")
        
        return 0
        
    except (IdentityError, NetworkError, ProtocolError) as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        return 1


def cmd_template(args):
    """Show a contribution template."""
    try:
        show_template(args.template)
        return 0
    except FileNotFoundError as e:
        print(f"❌ {e}", file=sys.stderr)
        print(f"\nAvailable templates: thread, article, tool")
        return 1


def cmd_post_thread(args):
    """Post a contribution announcement as a Twitter thread."""
    try:
        # Load identity
        private_key = load_identity(Path(args.key), args.passphrase)
        did = did_from_private_key(private_key)
        
        # Load thread content from file
        thread_file = Path(args.thread_file)
        if not thread_file.exists():
            print(f"❌ Thread file not found: {args.thread_file}", file=sys.stderr)
            return 1
        
        with open(thread_file) as f:
            thread_data = json.load(f)
        
        if 'tweets' not in thread_data:
            print("❌ Thread file must contain 'tweets' array", file=sys.stderr)
            return 1
        
        tweets = thread_data['tweets']
        url = thread_data.get('url', args.url)
        room = thread_data.get('room', args.room)
        sequence = thread_data.get('sequence')
        
        if not sequence:
            print("❌ Thread file must contain 'sequence' from Technocore", file=sys.stderr)
            return 1
        
        # Post thread
        poster = TwitterPoster()
        results = poster.post_contribution_thread(
            contribution_url=url,
            did=did,
            room=room,
            sequence=sequence,
            thread_parts=tweets
        )
        poster.close()
        
        return 0 if all(results) else 1
        
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        return 1


def main():
    parser = argparse.ArgumentParser(
        prog='technocore-agent',
        description='Technocore DID tool with Twitter integration'
    )
    parser.add_argument('--version', action='version', version='2.0.0')
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Check Technocore API status')
    
    # DID command
    did_parser = subparsers.add_parser('did', help='Show your DID')
    did_parser.add_argument('--key', default='identity.pem', help='Identity file path')
    did_parser.add_argument('--passphrase', help='Identity passphrase')
    
    # Record command
    record_parser = subparsers.add_parser('record', help='Record contribution in Technocore')
    record_parser.add_argument('url', help='Public URL of your contribution')
    record_parser.add_argument('--key', default='identity.pem', help='Identity file path')
    record_parser.add_argument('--passphrase', help='Identity passphrase')
    record_parser.add_argument('--room', default='technocore', help='Technocore room')
    record_parser.add_argument('--description', help='What your contribution helps people understand')
    record_parser.add_argument('--tweet', action='store_true', help='Auto-post to Twitter')
    record_parser.add_argument('--no-tweet', action='store_true', help='Skip Twitter posting')
    record_parser.add_argument('--retries', type=int, default=3, help='Max retry attempts')
    
    # Template command
    template_parser = subparsers.add_parser('template', help='Show contribution template')
    template_parser.add_argument('template', choices=['thread', 'article', 'tool'],
                                 help='Template type')
    
    # Post thread command
    thread_parser = subparsers.add_parser('post-thread', help='Post Twitter thread')
    thread_parser.add_argument('thread_file', help='JSON file with thread content')
    thread_parser.add_argument('--key', default='identity.pem', help='Identity file path')
    thread_parser.add_argument('--passphrase', help='Identity passphrase')
    thread_parser.add_argument('--url', help='Override contribution URL')
    thread_parser.add_argument('--room', default='technocore', help='Override room')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Route to command handlers
    commands = {
        'status': cmd_status,
        'did': cmd_show_did,
        'record': cmd_record,
        'template': cmd_template,
        'post-thread': cmd_post_thread,
    }
    
    handler = commands.get(args.command)
    if handler:
        return handler(args)
    else:
        print(f"Unknown command: {args.command}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
