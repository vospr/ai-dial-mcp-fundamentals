from typing import Optional, Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import CallToolResult, TextContent, GetPromptResult, ReadResourceResult, Resource, TextResourceContents, BlobResourceContents, Prompt
from pydantic import AnyUrl


class MCPClientStdio:
    """Handles MCP server connection via stdio transport (for Docker containers)"""

    def __init__(self, container_image: str = "mcp/duckduckgo:latest") -> None:
        """
        Initialize MCP client for stdio transport.
        
        Args:
            container_image: Docker container image to run (e.g., "mcp/duckduckgo:latest")
        """
        self.container_image = container_image
        self.session: Optional[ClientSession] = None
        self._streams_context = None
        self._session_context = None

    async def __aenter__(self):
        """
        Connect to MCP server via stdio transport using Docker container.
        
        The stdio transport runs the MCP server as a subprocess (Docker container in this case)
        and communicates via standard input/output streams.
        """
        
        # Step 1: Create StdioServerParameters for Docker container
        server_params = StdioServerParameters(
            command="docker",
            args=["run", "--rm", "-i", self.container_image],
            env=None
        )
        
        # Step 2: Create stdio streams context
        self._streams_context = stdio_client(server_params)
        
        # Step 3: Enter streams context and get read/write streams
        read_stream, write_stream = await self._streams_context.__aenter__()
        
        # Step 4: Create session context
        self._session_context = ClientSession(read_stream, write_stream)
        
        # Step 5: Enter session context
        self.session = await self._session_context.__aenter__()
        
        # Step 6: Initialize session and print capabilities
        init_result = await self.session.initialize()
        print(f"🔗 Connected to MCP Server via stdio: {self.container_image}")
        print(f"📋 Server Capabilities: {init_result}")
        
        # Step 7: Return self
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """
        Disconnect from MCP server and clean up resources.
        
        This will automatically stop the Docker container as it was run with --rm flag.
        """
        
        # Shutdown session context if present
        if self.session and self._session_context:
            await self._session_context.__aexit__(exc_type, exc_val, exc_tb)
        
        # Shutdown streams context if present (stops Docker container)
        if self._streams_context:
            await self._streams_context.__aexit__(exc_type, exc_val, exc_tb)
        
        print(f"🔌 Disconnected from MCP Server: {self.container_image}")

    async def get_tools(self) -> list[dict[str, Any]]:
        """Get available tools from MCP server"""
        if not self.session:
            raise RuntimeError("MCP client not connected. Call connect() first.")
        
        # Step 1: Get tools from MCP server
        tools_response = await self.session.list_tools()
        
        # Step 2: Convert MCP tools to DIAL API format
        dial_tools = []
        for tool in tools_response.tools:
            dial_tool = {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.inputSchema
                }
            }
            dial_tools.append(dial_tool)
        
        return dial_tools

    async def call_tool(self, tool_name: str, tool_args: dict[str, Any]) -> Any:
        """Call a specific tool on the MCP server"""
        if not self.session:
            raise RuntimeError("MCP client not connected. Call connect() first.")
        
        # Step 1: Call the tool
        tool_result: CallToolResult = await self.session.call_tool(tool_name, tool_args)
        
        # Step 2: Get first content item
        content = tool_result.content[0]
        
        # Step 3: Print tool execution
        print(f"    ⚙️ Tool Result: {content}\n")
        
        # Step 4: Return appropriate content
        if isinstance(content, TextContent):
            return content.text
        else:
            return content

    async def get_resources(self) -> list[Resource]:
        """Get available resources from MCP server"""
        if not self.session:
            raise RuntimeError("MCP client not connected.")
        
        try:
            resources_response = await self.session.list_resources()
            return resources_response.resources
        except Exception as e:
            print(f"⚠️  MCP server does not support resources: {e}")
            return []

    async def get_resource(self, uri: AnyUrl) -> str:
        """Get specific resource content"""
        if not self.session:
            raise RuntimeError("MCP client not connected.")
        
        # Step 1: Get resource by URI
        resource_response: ReadResourceResult = await self.session.read_resource(uri)
        
        # Step 2: Get first content item
        content = resource_response.contents[0]
        
        # Step 3: Return appropriate content type
        if isinstance(content, TextResourceContents):
            return content.text
        elif isinstance(content, BlobResourceContents):
            return content.blob
        else:
            return str(content)

    async def get_prompts(self) -> list[Prompt]:
        """Get available prompts from MCP server"""
        if not self.session:
            raise RuntimeError("MCP client not connected.")
        
        try:
            prompts_response = await self.session.list_prompts()
            return prompts_response.prompts
        except Exception as e:
            print(f"⚠️  MCP server does not support prompts: {e}")
            return []

    async def get_prompt(self, name: str) -> str:
        """Get specific prompt content"""
        if not self.session:
            raise RuntimeError("MCP client not connected.")
        
        # Step 1: Get prompt by name
        prompt_response: GetPromptResult = await self.session.get_prompt(name)
        
        # Step 2: Initialize combined content
        combined_content = ""
        
        # Step 3: Iterate through messages
        for message in prompt_response.messages:
            if hasattr(message, 'content'):
                if isinstance(message.content, TextContent):
                    combined_content += message.content.text + "\n"
                elif isinstance(message.content, str):
                    combined_content += message.content + "\n"
        
        # Step 4: Return combined content
        return combined_content

