import asyncio
import os
import sys
from pathlib import Path

# Add agent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from agent.mcp_client import MCPClient
from agent.dial_client import DialClient
from agent.models.message import Message, Role
from agent.prompts import SYSTEM_PROMPT

# Get DIAL API configuration from environment
DIAL_ENDPOINT = "https://ai-proxy.lab.epam.com"
API_KEY = os.getenv('DIAL_API_KEY', 'dial-fxbasxs2h6t7brhnbqs36omhe2y')


def print_separator(title: str = ""):
    print(f"\n{'='*100}")
    if title:
        print(f"  {title}")
        print(f"{'='*100}")


async def run_test_case(dial_client: MCPClient, test_name: str, user_query: str):
    """Run a single test case with fresh conversation"""
    print_separator(f"TEST: {test_name}")
    print(f"User Query: {user_query}")
    
    # Create fresh conversation for each test
    test_messages = [
        Message(role=Role.SYSTEM, content=SYSTEM_PROMPT),
        Message(role=Role.USER, content=user_query)
    ]
    
    try:
        # Get assistant response
        ai_response = await dial_client.get_completion(test_messages)
        
        print(f"\n✅ Test PASSED")
        print(f"{'='*100}\n")
        
        return True
    except Exception as e:
        print(f"\n❌ Test FAILED: {str(e)}")
        print(f"{'='*100}\n")
        return False


async def main():
    print_separator("🎯 MCP-BASED USER MANAGEMENT AGENT - COMPREHENSIVE TEST SUITE")
    
    # Check if MCP server is available
    print("\n🔍 Checking MCP server availability...")
    
    try:
        async with MCPClient(mcp_server_url="http://localhost:8005/mcp") as mcp_client:
            print("✅ Successfully connected to MCP server!")
            
            # Get available resources
            print("\n📦 Checking MCP resources...")
            resources = await mcp_client.get_resources()
            if resources:
                print(f"✅ Found {len(resources)} resource(s)")
                for resource in resources:
                    print(f"   - {resource.name}: {resource.uri}")
            else:
                print("   ⚠️  No resources available (this is OK)")
            
            # Get available tools
            print("\n🔧 Checking MCP tools...")
            tools = await mcp_client.get_tools()
            print(f"✅ Found {len(tools)} tool(s):")
            for tool in tools:
                print(f"   - {tool['function']['name']}")
            
            # Get available prompts
            print("\n📝 Checking MCP prompts...")
            prompts = await mcp_client.get_prompts()
            if prompts:
                print(f"✅ Found {len(prompts)} prompt(s)")
                for prompt in prompts:
                    print(f"   - {prompt.name}")
            else:
                print("   ⚠️  No prompts available (this is OK)")
            
            # Create DialClient
            print("\n🤖 Initializing DIAL Client...")
            
            # Build initial messages with system prompt and MCP prompts
            initial_messages = [Message(role=Role.SYSTEM, content=SYSTEM_PROMPT)]
            
            if prompts:
                for prompt in prompts:
                    prompt_content = await mcp_client.get_prompt(prompt.name)
                    initial_messages.append(Message(
                        role=Role.USER,
                        content=f"[MCP Guidance - {prompt.name}]:\n{prompt_content}"
                    ))
            
            dial_client = DialClient(
                api_key=API_KEY,
                endpoint=DIAL_ENDPOINT,
                tools=tools,
                mcp_client=mcp_client
            )
            
            print("✅ DIAL Client initialized with all tools")
            
            print_separator("Starting Automated Tests")
            
            test_results = []
            
            # Test 1: Search users by name
            messages_1 = initial_messages.copy()
            messages_1.append(Message(role=Role.USER, content="Search for users with the name John"))
            test_results.append(await run_test_wrapper(dial_client, messages_1, "Search Users by Name"))
            
            # Test 2: Get user by ID
            messages_2 = initial_messages.copy()
            messages_2.append(Message(role=Role.USER, content="Get information about user with ID 1"))
            test_results.append(await run_test_wrapper(dial_client, messages_2, "Get User by ID"))
            
            # Test 3: Search users by surname
            messages_3 = initial_messages.copy()
            messages_3.append(Message(role=Role.USER, content="Find all users with surname Smith"))
            test_results.append(await run_test_wrapper(dial_client, messages_3, "Search Users by Surname"))
            
            # Test 4: Add new user
            messages_4 = initial_messages.copy()
            messages_4.append(Message(
                role=Role.USER,
                content="Add a new user named Alice Johnson with email alice.johnson@test.com. "
                        "Her about_me should mention she loves hiking and photography. "
                        "Make her company EPAM Systems."
            ))
            test_results.append(await run_test_wrapper(dial_client, messages_4, "Add New User"))
            
            # Test 5: Search for newly created user
            messages_5 = initial_messages.copy()
            messages_5.append(Message(role=Role.USER, content="Find users with surname Johnson"))
            test_results.append(await run_test_wrapper(dial_client, messages_5, "Find New User"))
            
            # Test 6: Update user
            messages_6 = initial_messages.copy()
            messages_6.append(Message(role=Role.USER, content="Update user ID 1's company to 'Tech Corp'"))
            test_results.append(await run_test_wrapper(dial_client, messages_6, "Update User"))
            
            # Test 7: Search by gender
            messages_7 = initial_messages.copy()
            messages_7.append(Message(role=Role.USER, content="Show me all female users"))
            test_results.append(await run_test_wrapper(dial_client, messages_7, "Search by Gender"))
            
            # Test 8: Complex search
            messages_8 = initial_messages.copy()
            messages_8.append(Message(
                role=Role.USER,
                content="Find male users with Gmail email addresses"
            ))
            test_results.append(await run_test_wrapper(dial_client, messages_8, "Complex Search"))
            
            # Print Summary
            print_separator("📊 TEST SUMMARY")
            total_tests = len(test_results)
            passed_tests = sum(test_results)
            failed_tests = total_tests - passed_tests
            
            print(f"\nTotal Tests: {total_tests}")
            print(f"✅ Passed: {passed_tests}")
            print(f"❌ Failed: {failed_tests}")
            print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
            
            print_separator()
            print("🎉 All automated tests completed!")
            print_separator()
            
            # Note about delete test
            print("\n⚠️  Note: User deletion test is not included in automated tests")
            print("   to avoid modifying the database. To test deletion manually:")
            print("   Run: python agent/app.py")
            print("   Then: Delete user with ID <user_id>")
            print()
            
    except Exception as e:
        print(f"\n❌ Failed to connect to MCP server: {e}")
        print("\n⚠️  Make sure the MCP server is running:")
        print("   1. Start User Service: docker compose up -d (from project root)")
        print("   2. Start MCP Server: python mcp_server/server.py")
        print("\n   Then run this test again.")
        return


async def run_test_wrapper(dial_client: DialClient, messages: list[Message], test_name: str):
    """Wrapper to run test with proper error handling"""
    print_separator(f"TEST: {test_name}")
    print(f"User Query: {messages[-1].content}")
    
    try:
        ai_response = await dial_client.get_completion(messages)
        print(f"\n✅ Test PASSED")
        print(f"{'='*100}\n")
        return True
    except Exception as e:
        print(f"\n❌ Test FAILED: {str(e)}")
        print(f"{'='*100}\n")
        return False


if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    asyncio.run(main())

