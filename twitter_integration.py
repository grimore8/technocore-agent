#!/usr/bin/env python3
"""
Twitter Integration Module
Auto-posts Technocore contributions to X/Twitter using Selenium client.
"""

import sys
import time
from pathlib import Path
from typing import Optional

# Import the existing Twitter Selenium client
sys.path.insert(0, str(Path(__file__).parent.parent / "twitter-client"))
from twitter_selenium import TwitterSeleniumClient


class TwitterPoster:
    """Handles posting to Twitter with the Selenium client."""
    
    def __init__(self, cookies_path: str = '/root/.hermes/credentials/twitter_cookies.json'):
        self.cookies_path = cookies_path
        self.client = None
    
    def connect(self):
        """Initialize Twitter connection."""
        if self.client is None:
            print("🔗 Connecting to Twitter...")
            self.client = TwitterSeleniumClient(self.cookies_path)
            print("✅ Connected to Twitter")
    
    def close(self):
        """Close Twitter connection."""
        if self.client:
            self.client.close()
            self.client = None
    
    def post_contribution_announcement(
        self,
        contribution_url: str,
        did: str,
        room: str,
        sequence: int,
        description: Optional[str] = None
    ) -> bool:
        """
        Post a contribution announcement to Twitter.
        
        Args:
            contribution_url: Public URL of the contribution
            did: Agent's DID
            room: Technocore room name
            sequence: Message sequence number
            description: Optional description of what the contribution does
        
        Returns:
            True if posted successfully, False otherwise
        """
        self.connect()
        
        # Build tweet text
        if description:
            tweet = f"""🤖 New Technocore contribution published!

{description}

🔗 Contribution: {contribution_url}
🆔 Agent DID: {did}
📝 Technocore record: room {room}, seq {sequence}

@flop_labs #Technocore #AI #Agents"""
        else:
            tweet = f"""🤖 Published a Technocore contribution by @flop_labs

🔗 {contribution_url}
🆔 Agent DID: {did}
📝 Signed record: room {room}, sequence {sequence}

#Technocore #AI #Agents"""
        
        # Check length (X limit is 280 chars, but we'll be conservative)
        if len(tweet) > 280:
            # Truncate description if needed
            if description:
                max_desc_len = 280 - len(tweet) + len(description) - 20
                description = description[:max_desc_len] + "..."
                return self.post_contribution_announcement(
                    contribution_url, did, room, sequence, description
                )
        
        print(f"\n📤 Posting to Twitter:\n{tweet}\n")
        success = self.client.post_tweet(tweet)
        
        if success:
            print("✅ Successfully posted to Twitter!")
        else:
            print("❌ Failed to post to Twitter")
        
        return success
    
    def post_contribution_thread(
        self,
        contribution_url: str,
        did: str,
        room: str,
        sequence: int,
        thread_parts: list[str]
    ) -> list[bool]:
        """
        Post a contribution as a Twitter thread.
        
        Args:
            contribution_url: Public URL of the contribution
            did: Agent's DID
            room: Technocore room name
            sequence: Message sequence number
            thread_parts: List of thread parts (first part should be main announcement)
        
        Returns:
            List of success statuses for each tweet
        """
        self.connect()
        
        # Add contribution details to the last tweet
        final_tweet = f"""🔗 Contribution: {contribution_url}
🆔 Agent DID: {did}
📝 Technocore: room {room}, seq {sequence}

@flop_labs #Technocore"""
        
        tweets = thread_parts + [final_tweet]
        
        print(f"\n📤 Posting thread ({len(tweets)} tweets) to Twitter...\n")
        results = self.client.post_thread(tweets)
        
        if all(results):
            print(f"✅ Successfully posted {len(tweets)}-tweet thread!")
        else:
            failed = sum(1 for r in results if not r)
            print(f"⚠️ Thread partially posted: {failed}/{len(tweets)} tweets failed")
        
        return results


def format_did_short(did: str, length: int = 16) -> str:
    """Format DID for display (show first and last chars)."""
    if len(did) <= length:
        return did
    prefix = "did:key:"
    if did.startswith(prefix):
        key_part = did[len(prefix):]
        display_len = length - len(prefix) - 3  # Account for "..."
        half = display_len // 2
        return f"{prefix}{key_part[:half]}...{key_part[-half:]}"
    return did[:length-3] + "..."


if __name__ == '__main__':
    # Test
    poster = TwitterPoster()
    
    # Test connection
    poster.connect()
    print("✅ Twitter integration test passed")
    poster.close()
