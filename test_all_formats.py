#!/usr/bin/env python3
"""
Test different API formats and services with the provided credentials
"""

import asyncio
import aiohttp
import base64

async def test_all_credential_formats():
    """Test the credentials in different formats and services."""
    
    api_key = "0aa4a7f23e11dc76f420ee5feb731530"
    secret = "8322cf95432fcf000b433ecb70f7c864e10cbfa30fc6f4cbbb5f06113fdbf4e3"
    board_id = "7K5nDbfk"
    
    print("🔍 Testing Credentials with Multiple Formats")
    print("=" * 50)
    print(f"API Key: {api_key}")
    print(f"Secret: {secret[:20]}...")
    print(f"Board ID: {board_id}")
    print()
    
    async with aiohttp.ClientSession() as session:
        
        # Test 1: Standard Trello format
        print("Test 1: Standard Trello API")
        url1 = "https://api.trello.com/1/members/me"
        params1 = {'key': api_key, 'token': secret}
        
        async with session.get(url1, params=params1) as response:
            print(f"   Status: {response.status}")
            if response.status == 200:
                data = await response.json()
                print(f"   ✅ Success: {data.get('fullName', 'Unknown')}")
                return True
            else:
                text = await response.text()
                print(f"   ❌ Failed: {text[:100]}")
        
        # Test 2: Try as OAuth credentials
        print("\nTest 2: OAuth-style authentication")
        headers2 = {
            'Authorization': f'OAuth oauth_consumer_key="{api_key}", oauth_token="{secret}"'
        }
        
        async with session.get(url1, headers=headers2) as response:
            print(f"   Status: {response.status}")
            if response.status == 200:
                data = await response.json()
                print(f"   ✅ Success: {data.get('fullName', 'Unknown')}")
                return True
            else:
                text = await response.text()
                print(f"   ❌ Failed: {text[:100]}")
        
        # Test 3: Basic Auth
        print("\nTest 3: Basic Authentication")
        auth_string = f"{api_key}:{secret}"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
        headers3 = {'Authorization': f'Basic {auth_b64}'}
        
        async with session.get(url1, headers=headers3) as response:
            print(f"   Status: {response.status}")
            if response.status == 200:
                data = await response.json()
                print(f"   ✅ Success: {data.get('fullName', 'Unknown')}")
                return True
            else:
                text = await response.text()
                print(f"   ❌ Failed: {text[:100]}")
        
        # Test 4: Try different Trello endpoints
        print("\nTest 4: Testing different endpoints")
        test_urls = [
            "https://api.trello.com/1/tokens/me",
            f"https://api.trello.com/1/boards/{board_id}",
            "https://api.trello.com/1/members/me/boards"
        ]
        
        for test_url in test_urls:
            async with session.get(test_url, params=params1) as response:
                print(f"   {test_url}: {response.status}")
                if response.status == 200:
                    print(f"   ✅ This endpoint works!")
                    return True
        
        # Test 5: Check if these are JIRA credentials
        print("\nTest 5: Testing as JIRA credentials")
        jira_urls = [
            "https://your-domain.atlassian.net/rest/api/3/myself",
            "https://api.atlassian.com/ex/jira/your-cloud-id/rest/api/3/myself"
        ]
        
        jira_auth = base64.b64encode(f"{api_key}:{secret}".encode()).decode()
        jira_headers = {
            'Authorization': f'Basic {jira_auth}',
            'Content-Type': 'application/json'
        }
        
        for jira_url in jira_urls:
            try:
                async with session.get(jira_url, headers=jira_headers) as response:
                    print(f"   {jira_url}: {response.status}")
                    if response.status == 200:
                        print(f"   ✅ JIRA credentials detected!")
                        return True
            except:
                pass
        
        # Test 6: Check if board ID is valid format
        print(f"\nTest 6: Board ID analysis")
        print(f"   Board ID '{board_id}' length: {len(board_id)} characters")
        print(f"   Expected Trello board ID: 8-24 characters")
        
        if len(board_id) == 8:
            print("   ✅ Board ID length matches Trello format")
        else:
            print("   ⚠️  Board ID length unusual for Trello")
    
    return False

async def suggest_alternatives():
    """Suggest alternative approaches."""
    print("\n" + "=" * 50)
    print("🎯 ALTERNATIVE SOLUTIONS")
    print("=" * 50)
    
    print("\n1. 🆓 Create Fresh Trello Credentials (Recommended)")
    print("   • Go to https://trello.com (sign up if needed)")
    print("   • Visit https://trello.com/app-key")
    print("   • Get new API key + token (takes 2 minutes)")
    
    print("\n2. 🔄 Use JIRA Instead")
    print("   • These credentials might be for JIRA")
    print("   • I can configure the agent for JIRA")
    print("   • Just need your JIRA server URL")
    
    print("\n3. 🎮 Demo Mode")
    print("   • I can create a mock/demo mode")
    print("   • Shows how the agent works without real API")
    print("   • Perfect for understanding the concept")
    
    print("\n4. 📋 Different Platform")
    print("   • GitHub Issues")
    print("   • Azure DevOps")
    print("   • Linear")
    print("   • Asana")

async def main():
    """Main test function."""
    success = await test_all_credential_formats()
    
    if not success:
        print("\n❌ None of the credential formats worked")
        await suggest_alternatives()
    else:
        print("\n✅ Found working credential format!")

if __name__ == "__main__":
    asyncio.run(main())
