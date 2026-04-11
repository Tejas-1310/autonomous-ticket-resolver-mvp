#!/usr/bin/env python3
"""
Verify Trello credential format and test different combinations
"""

import asyncio
import aiohttp

async def test_trello_combinations():
    """Test different credential combinations."""
    
    # Your provided credentials
    api_key = "0aa4a7f23e11dc76f420ee5feb731530"
    secret_token = "8322cf95432fcf000b433ecb70f7c864e10cbfa30fc6f4cbbb5f06113fdbf4e3"
    board_id = "7K5nDbfk"
    
    print("🔍 Testing Trello Credentials")
    print("=" * 40)
    print(f"API Key: {api_key}")
    print(f"Secret/Token: {secret_token[:20]}...")
    print(f"Board ID: {board_id}")
    print()
    
    # Test 1: Direct API call with your credentials
    print("Test 1: Testing /members/me endpoint")
    url = "https://api.trello.com/1/members/me"
    params = {
        'key': api_key,
        'token': secret_token
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params) as response:
            print(f"Status: {response.status}")
            
            if response.status == 200:
                data = await response.json()
                print(f"✅ Success! Connected as: {data.get('fullName', 'Unknown')}")
                print(f"Username: {data.get('username', 'Unknown')}")
                
                # Test board access
                print(f"\nTest 2: Testing board access for {board_id}")
                board_url = f"https://api.trello.com/1/boards/{board_id}"
                
                async with session.get(board_url, params=params) as board_response:
                    print(f"Board Status: {board_response.status}")
                    
                    if board_response.status == 200:
                        board_data = await board_response.json()
                        print(f"✅ Board found: {board_data.get('name', 'Unknown')}")
                        
                        # List the lists in the board
                        lists_url = f"https://api.trello.com/1/boards/{board_id}/lists"
                        async with session.get(lists_url, params=params) as lists_response:
                            if lists_response.status == 200:
                                lists_data = await lists_response.json()
                                print(f"✅ Found {len(lists_data)} lists:")
                                for list_item in lists_data:
                                    print(f"   - {list_item['name']}")
                            else:
                                print(f"❌ Failed to get lists: {lists_response.status}")
                    else:
                        board_text = await board_response.text()
                        print(f"❌ Board access failed: {board_text}")
                
                return True
            else:
                text = await response.text()
                print(f"❌ Authentication failed: {text}")
                
                # Check if it's an API key format issue
                if "invalid key" in text.lower():
                    print("\n💡 Troubleshooting:")
                    print("1. Go to https://trello.com/app-key")
                    print("2. Make sure you're logged into Trello")
                    print("3. Copy the API Key (should be 32 characters)")
                    print("4. Click 'Token' link to generate a token")
                    print("5. The token should be much longer (64+ characters)")
                
                return False

if __name__ == "__main__":
    success = asyncio.run(test_trello_combinations())
    
    if not success:
        print("\n🔧 Next Steps:")
        print("1. Visit https://trello.com/app-key")
        print("2. Get your API Key (32 chars)")
        print("3. Generate Token (64+ chars)")
        print("4. Verify board exists at https://trello.com/b/7K5nDbfk")
