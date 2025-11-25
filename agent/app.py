import asyncio
import json
import os

from mcp import Resource
from mcp.types import Prompt

from agent.mcp_client import MCPClient
from agent.dial_client import DialClient
from agent.models.message import Message, Role
from agent.prompts import SYSTEM_PROMPT

# Get DIAL API configuration from environment
DIAL_ENDPOINT = "https://ai-proxy.lab.epam.com"
API_KEY = os.getenv('DIAL_API_KEY', 'dial-fxbasxs2h6t7brhnbqs36omhe2y')

# https://remote.mcpservers.org/fetch/mcp
# Pay attention that `fetch` doesn't have resources and prompts

async def main():
    #TODO:
    # 1. Create MCP client and open connection to the MCP server (use `async with {YOUR_MCP_CLIENT} as mcp_client`),
    #    mcp_server_url="http://localhost:8005/mcp"
    # 2. Get Available MCP Resources and print them
    # 3. Get Available MCP Tools, assign to `tools` variable, print tool as well
    # 4. Create DialClient
    # 5. Create list with messages and add there SYSTEM_PROMPT with instructions to LLM
    # 6. Add to messages Prompts from MCP server as User messages
    # 7. Create console chat (infinite loop + ability to exit from chat + preserve message history after the call to dial client)
    
    # Step 1: Create MCP client and connect to server
    async with MCPClient(mcp_server_url="http://localhost:8005/mcp") as mcp_client:
        
        print("\n" + "="*100)
        print("🚀 User Management Agent with MCP")
        print("="*100)
        
        # Step 2: Get and print available MCP resources
        print("\n📦 Getting available MCP resources...")
        resources = await mcp_client.get_resources()
        if resources:
            print(f"✅ Found {len(resources)} resource(s):")
            for resource in resources:
                print(f"   - {resource.name}: {resource.uri}")
        else:
            print("   No resources available")
        
        # Step 3: Get and print available MCP tools
        print("\n🔧 Getting available MCP tools...")
        tools = await mcp_client.get_tools()
        print(f"✅ Found {len(tools)} tool(s):")
        for tool in tools:
            print(f"   - {tool['function']['name']}: {tool['function']['description'][:80]}...")
        
        # Get available prompts
        print("\n📝 Getting available MCP prompts...")
        prompts = await mcp_client.get_prompts()
        if prompts:
            print(f"✅ Found {len(prompts)} prompt(s):")
            for prompt in prompts:
                print(f"   - {prompt.name}: {prompt.description}")
        else:
            print("   No prompts available")
        
        # Step 4: Create DialClient
        dial_client = DialClient(
            api_key=API_KEY,
            endpoint=DIAL_ENDPOINT,
            tools=tools,
            mcp_client=mcp_client
        )
        
        # Step 5: Create messages list with system prompt
        messages = [
            Message(role=Role.SYSTEM, content=SYSTEM_PROMPT)
        ]
        
        # Step 6: Add MCP prompts to messages as context
        if prompts:
            print("\n📚 Loading MCP prompts as context...")
            for prompt in prompts:
                prompt_content = await mcp_client.get_prompt(prompt.name)
                messages.append(Message(
                    role=Role.USER,
                    content=f"[MCP Server Guidance - {prompt.name}]:\n{prompt_content}"
                ))
                print(f"   ✅ Loaded: {prompt.name}")
        
        # Step 7: Create console chat loop
        print("\n" + "="*100)
        print("💬 Chat started! Type 'exit' or 'quit' to end the conversation.")
        print("="*100 + "\n")
        
        while True:
            # Get user input
            user_input = input("👤 You: ").strip()
            
            # Check for exit commands
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Goodbye! Thanks for using the User Management Agent.")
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


if __name__ == "__main__":
    asyncio.run(main())
