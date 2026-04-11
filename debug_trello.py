#!/usr/bin/env python3
"""
Debug Trello connection
"""

import asyncio
import aiohttp
from dotenv import load_dotenv
import os

async def test_trello_direct():
    """Test Trello connection directly."""
    
    # Load environment variables
    load_dotenv()
    
    api_key = os.getenv('TRELLO_API_KEY')
    token = os.getenv('TRELLO_TOKEN')
    board_id = os.getenv('TRELLO_BOARD_ID')
    
    print(f"API Key: {api_key}")
    print(f"Token: {token[:20]}..." if token else "None")
    print(f"Board ID: {board_id}")
    print()
    
    # Test authentication
    url = "https://api.trello.com/1/members/me"
    params = {
        'key': api_key,
        'token': token
    }
    
    print(f"Testing URL: {url}")
    print(f"Params: key={api_key}, token={token[:10]}...")
    print()
    
    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params) as response:
            print(f"Status: {response.status}")
            
            if response.status == 200:
                data = await response.json()
                print(f"✅ Success! Connected as: {data.get('fullName', 'Unknown')}")
                print(f"Username: {data.get('username', 'Unknown')}")
                return True
            else:
                print(f"❌ Failed with status {response.status}")
                text = await response.text()
                print(f"Response: {text}")
                return False

if __name__ == "__main__":
    success = asyncio.run(test_trello_direct())
    print(f"\nResult: {'Success' if success else 'Failed'}")
