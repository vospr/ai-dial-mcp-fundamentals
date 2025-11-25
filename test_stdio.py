import asyncio
import os
import sys
from pathlib import Path

# Add agent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from agent.mcp_client_stdio import MCPClientStdio
from agent.dial_client import DialClient
from agent.models.message import Message, Role

# Get DIAL API configuration from environment
DIAL_ENDPOINT = "https://ai-proxy.lab.epam.com"
API_KEY = os.getenv('DIAL_API_KEY', 'dial-fxbasxs2h6t7brhnbqs36omhe2y')

DUCKDUCKGO_SYSTEM_PROMPT = """
You are a search assistant with DuckDuckGo web search capabilities.
Use the search tool to find information and present results clearly with sources.
"""


def print_separator(title: str = ""):
    print(f"\n{'='*100}")
    if title:
        print(f"  {title}")
        print(f"{'='*100}")


async def run_test_case(dial_client: DialClient, test_name: str, user_query: str):
    """Run a single test case with fresh conversation"""
    print_separator(f"TEST: {test_name}")
    print(f"User Query: {user_query}")
    
    # Create fresh conversation for each test
    test_messages = [
        Message(role=Role.SYSTEM, content=DUCKDUCKGO_SYSTEM_PROMPT),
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
    print_separator("🎯 MCP STDIO TRANSPORT - DUCKDUCKGO SEARCH TEST SUITE")
    
    print("\n📦 Pulling and starting DuckDuckGo Docker container...")
    print("   (This may take a moment on first run)")
    
    try:
        async with MCPClientStdio(container_image="mcp/duckduckgo:latest") as mcp_client:
            print("\n✅ Successfully connected to DuckDuckGo MCP server via stdio!")
            
            # Get available tools
            print("\n🔧 Checking available tools...")
            tools = await mcp_client.get_tools()
            print(f"✅ Found {len(tools)} tool(s):")
            for tool in tools:
                print(f"   - {tool['function']['name']}: {tool['function']['description']}")
            
            # Create DialClient
            print("\n🤖 Initializing DIAL Client...")
            dial_client = DialClient(
                api_key=API_KEY,
                endpoint=DIAL_ENDPOINT,
                tools=tools,
                mcp_client=mcp_client
            )
            
            print("✅ DIAL Client initialized")
            
            print_separator("Starting Automated Tests")
            
            test_results = []
            
            # Test 1: Simple search query
            test_results.append(await run_test_case(
                dial_client,
                "Simple Search Query",
                "Search for 'Model Context Protocol MCP'"
            ))
            
            # Test 2: Current events
            test_results.append(await run_test_case(
                dial_client,
                "Current Events Search",
                "What are the latest developments in AI?"
            ))
            
            # Test 3: Technical query
            test_results.append(await run_test_case(
                dial_client,
                "Technical Information",
                "How does Docker stdio transport work?"
            ))
            
            # Test 4: Specific information
            test_results.append(await run_test_case(
                dial_client,
                "Specific Information Query",
                "Who created the MCP protocol and when?"
            ))
            
            # Test 5: Multi-step reasoning
            test_results.append(await run_test_case(
                dial_client,
                "Multi-Step Reasoning",
                "Compare FastMCP and standard MCP implementations"
            ))
            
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
            print("Docker container will now stop automatically...")
            print_separator()
            
    except Exception as e:
        print(f"\n❌ Failed to connect to DuckDuckGo MCP server: {e}")
        print("\n⚠️  Make sure Docker is running and you have internet connection")
        print("   The mcp/duckduckgo:latest image will be pulled automatically")
        print("\n   Troubleshooting:")
        print("   1. Check Docker is running: docker ps")
        print("   2. Pull image manually: docker pull mcp/duckduckgo:latest")
        print("   3. Test container: docker run --rm -i mcp/duckduckgo:latest")
        return


if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    asyncio.run(main())

