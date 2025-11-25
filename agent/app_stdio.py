import asyncio
import os

from agent.mcp_client_stdio import MCPClientStdio
from agent.dial_client import DialClient
from agent.models.message import Message, Role
from agent.prompts import SYSTEM_PROMPT

# Get DIAL API configuration from environment
DIAL_ENDPOINT = "https://ai-proxy.lab.epam.com"
API_KEY = os.getenv('DIAL_API_KEY', 'dial-fxbasxs2h6t7brhnbqs36omhe2y')

# System prompt for DuckDuckGo search agent
DUCKDUCKGO_SYSTEM_PROMPT = """
You are an intelligent search assistant with access to DuckDuckGo web search capabilities.

## Your Role:
You help users find information on the web using DuckDuckGo search. You can search for any topic, 
answer questions, find current information, and provide relevant search results.

## Available Tools:
- **duckduckgo_search**: Search the web using DuckDuckGo. Returns relevant results with titles, URLs, and descriptions.

## Guidelines:
- Always use the search tool when users ask for information you don't know
- Present search results clearly with sources
- Summarize key findings from multiple results
- Provide URLs so users can explore further
- If search returns no results, suggest alternative search terms
- Be concise but informative in your responses

## Constraints:
- You only have web search capabilities via DuckDuckGo
- Stay focused on providing accurate information from search results
- Always cite sources (URLs) when presenting information
- Be transparent about what comes from search vs. your knowledge

Remember: Your goal is to help users find and understand information from the web efficiently.
"""


async def main():
    """
    Main application for DuckDuckGo Search Agent using stdio MCP transport.
    
    This demonstrates how to use MCP servers that communicate via stdio (standard input/output)
    instead of HTTP. The DuckDuckGo MCP server runs in a Docker container and uses stdio
    for JSON-RPC communication.
    """
    
    print("\n" + "="*100)
    print("🦆 DuckDuckGo Search Agent with MCP (stdio transport)")
    print("="*100)
    
    print("\n📦 Starting DuckDuckGo MCP server in Docker container...")
    print("   (This will pull the mcp/duckduckgo:latest image if not cached)")
    
    try:
        # Connect to DuckDuckGo MCP server via stdio
        async with MCPClientStdio(container_image="mcp/duckduckgo:latest") as mcp_client:
            
            print("\n✅ Docker container started and MCP server connected!")
            print("   To verify: docker ps --filter 'ancestor=mcp/duckduckgo:latest'")
            
            # Get available resources
            print("\n📦 Checking MCP resources...")
            resources = await mcp_client.get_resources()
            if resources:
                print(f"✅ Found {len(resources)} resource(s):")
                for resource in resources:
                    print(f"   - {resource.name}: {resource.uri}")
            else:
                print("   ⚠️  No resources available (expected for DuckDuckGo server)")
            
            # Get available tools
            print("\n🔧 Checking MCP tools...")
            tools = await mcp_client.get_tools()
            print(f"✅ Found {len(tools)} tool(s):")
            for tool in tools:
                print(f"   - {tool['function']['name']}: {tool['function']['description'][:80]}...")
            
            # Get available prompts
            print("\n📝 Checking MCP prompts...")
            prompts = await mcp_client.get_prompts()
            if prompts:
                print(f"✅ Found {len(prompts)} prompt(s)")
                for prompt in prompts:
                    print(f"   - {prompt.name}")
            else:
                print("   ⚠️  No prompts available (expected for DuckDuckGo server)")
            
            # Create DialClient
            print("\n🤖 Initializing DIAL Client...")
            dial_client = DialClient(
                api_key=API_KEY,
                endpoint=DIAL_ENDPOINT,
                tools=tools,
                mcp_client=mcp_client
            )
            
            # Create messages list with system prompt
            messages = [
                Message(role=Role.SYSTEM, content=DUCKDUCKGO_SYSTEM_PROMPT)
            ]
            
            print("✅ DIAL Client initialized with DuckDuckGo search tool")
            
            # Start console chat loop
            print("\n" + "="*100)
            print("💬 Chat started! Type 'exit' or 'quit' to end the conversation.")
            print("💡 Try asking: 'Search for latest AI news' or 'What is MCP protocol?'")
            print("="*100 + "\n")
            
            while True:
                # Get user input
                user_input = input("👤 You: ").strip()
                
                # Check for exit commands
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("\n👋 Goodbye! Stopping Docker container...")
                    break
                
                # Skip empty inputs
                if not user_input:
                    continue
                
                # Add user message to conversation
                messages.append(Message(role=Role.USER, content=user_input))
                
                try:
                    # Get AI response with tool calling
                    ai_response = await dial_client.get_completion(messages)
                    
                    # Add AI response to conversation history
                    messages.append(ai_response)
                    
                except Exception as e:
                    print(f"\n❌ Error: {str(e)}\n")
                    # Remove the last user message if there was an error
                    messages.pop()
        
        print("\n✅ Docker container stopped and resources cleaned up")
        
    except Exception as e:
        print(f"\n❌ Failed to start DuckDuckGo MCP server: {e}")
        print("\n⚠️  Make sure Docker is running and you have internet connection")
        print("   The container will be pulled automatically on first run")
        return


if __name__ == "__main__":
    asyncio.run(main())

