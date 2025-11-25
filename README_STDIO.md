# MCP stdio Transport - DuckDuckGo Search Agent

This branch demonstrates how to use MCP servers with **stdio transport** instead of HTTP. The stdio transport is commonly used for containerized MCP servers that run in Docker.

## 🎯 What's Different?

### Original Implementation (main branch)
- Uses `streamablehttp_client` for HTTP communication
- Connects to a persistent MCP server on `http://localhost:8005/mcp`
- Server runs independently (FastMCP server)
- Manages users in a database

### stdio Implementation (this branch)
- Uses `stdio_client` for stdin/stdout communication
- Runs MCP server in a Docker container
- Container starts/stops with client connection
- Provides DuckDuckGo web search capabilities

---

## 📋 Requirements

- Python 3.11+
- Docker installed and running
- Internet connection (to pull Docker image and search)
- DIAL API key

---

## 🚀 Quick Start

### Step 1: Setup Python Environment

**On Windows (PowerShell):**
```powershell
cd C:\Users\AndreyPopov\ai-dial-mcp-fundamentals
python -m venv .venv
.venv\Scripts\activate
pip install -r agent/requirements.txt
```

**On WSL/Linux:**
```bash
cd /mnt/c/Users/AndreyPopov/ai-dial-mcp-fundamentals
python3 -m venv .venv
source .venv/bin/activate
pip install -r agent/requirements.txt
```

### Step 2: Verify Docker is Running

```bash
docker ps
# Should return without errors
```

### Step 3: Run the DuckDuckGo Search Agent

**Interactive Mode:**
```bash
python agent/app_stdio.py
```

**Automated Tests:**
```bash
python test_stdio.py
```

---

## 🔍 How It Works

### 1. **Docker Container Lifecycle**

When you start the agent:
```python
async with MCPClientStdio(container_image="mcp/duckduckgo:latest") as mcp_client:
    # Container starts here
    ...
# Container stops here (--rm flag cleans up)
```

Behind the scenes:
```bash
# Executed automatically
docker run --rm -i mcp/duckduckgo:latest

# Verify it's running (in another terminal)
docker ps --filter 'ancestor=mcp/duckduckgo:latest'
```

### 2. **stdio Communication**

```
Agent Process          Docker Container
     │                       │
     │  stdin: JSON-RPC      │
     ├──────────────────────▶│
     │  {"method": "tools/call", ...}
     │                       │
     │  stdout: JSON-RPC     │
     │◀──────────────────────┤
     │  {"result": {...}}    │
     │                       │
```

### 3. **Tool Execution Flow**

```
User: "Search for MCP protocol"
    ↓
Agent (LLM) decides to use duckduckgo_search tool
    ↓
MCPClientStdio.call_tool("duckduckgo_search", {"query": "MCP protocol"})
    ↓
Send JSON-RPC request to container via stdin
    ↓
Container executes DuckDuckGo search
    ↓
Return results via stdout
    ↓
Agent synthesizes and presents results
```

---

## 📁 Key Files

```
agent/
├── mcp_client_stdio.py    # stdio transport implementation
├── app_stdio.py           # DuckDuckGo search agent
├── dial_client.py         # LLM integration (unchanged)
├── models/message.py      # Message models (unchanged)
└── prompts.py            # System prompts (unchanged)

test_stdio.py              # Automated tests
README_STDIO.md           # This file
STEPS.md                  # Updated with transport comparison
```

---

## 🔧 Implementation Details

### MCPClientStdio Class

**Key Differences from HTTP version:**

```python
# HTTP Version (mcp_client.py)
def __init__(self, mcp_server_url: str):
    self.mcp_server_url = mcp_server_url
    # Uses streamablehttp_client

# stdio Version (mcp_client_stdio.py)  
def __init__(self, container_image: str):
    self.container_image = container_image
    # Uses stdio_client with StdioServerParameters
```

**Connection Setup:**

```python
async def __aenter__(self):
    # Define Docker container parameters
    server_params = StdioServerParameters(
        command="docker",
        args=["run", "--rm", "-i", self.container_image],
        env=None
    )
    
    # Create stdio streams
    self._streams_context = stdio_client(server_params)
    read_stream, write_stream = await self._streams_context.__aenter__()
    
    # Rest is same as HTTP version
    self._session_context = ClientSession(read_stream, write_stream)
    self.session = await self._session_context.__aenter__()
    await self.session.initialize()
    
    return self
```

---

## 🧪 Testing

### Automated Test Suite

```bash
python test_stdio.py
```

**Tests include:**
1. Simple search query
2. Current events search
3. Technical information query
4. Specific information retrieval
5. Multi-step reasoning with search

### Manual Testing

```bash
python agent/app_stdio.py
```

**Try these queries:**
- "Search for Model Context Protocol"
- "What are the latest AI developments?"
- "How does Docker stdio transport work?"
- "Who created FastMCP?"
- "Compare MCP to LangChain"

---

## 🐛 Troubleshooting

### Error: "Cannot connect to Docker daemon"

**Solution:**
```bash
# Start Docker Desktop (Windows/Mac)
# Or start Docker service (Linux)
sudo systemctl start docker
```

### Error: "Image not found: mcp/duckduckgo:latest"

**Solution:**
```bash
# Pull the image manually
docker pull mcp/duckduckgo:latest

# Verify it's downloaded
docker images | grep duckduckgo
```

### Error: "Container starts but no response"

**Check container logs:**
```bash
# Find container ID
docker ps --filter 'ancestor=mcp/duckduckgo:latest'

# View logs
docker logs <container_id>
```

### Slow First Run

The first run will be slower because:
1. Docker pulls the image (~50-100MB)
2. Container initializes
3. Search API connects

Subsequent runs are faster (~1-2 seconds to start).

---

## 📊 Performance Comparison

| Metric | HTTP Transport | stdio Transport |
|--------|---------------|-----------------|
| **Initial Connection** | ~100ms | ~1-3s (container start) |
| **Tool Call Latency** | ~50-100ms | ~100-200ms |
| **Memory Usage** | Shared (server) | Isolated (per-client) |
| **Concurrent Clients** | Multiple | One per container |
| **Cleanup** | Manual (server keeps running) | Automatic (--rm flag) |

---

## 🔐 Security Benefits

### stdio Transport Advantages:
1. **Process Isolation:** Container can't access host filesystem
2. **Resource Limits:** Docker can limit CPU/memory usage
3. **Network Isolation:** Container doesn't need network access to host
4. **Ephemeral:** No persistent state, fresh start each time
5. **Auditable:** All communication via stdin/stdout can be logged

### Use Cases for stdio:
- ✅ Third-party/public MCP servers
- ✅ Untrusted tool execution
- ✅ Sandboxed environments
- ✅ Short-lived sessions
- ✅ Resource-constrained scenarios

---

## 🎓 Learning Objectives

By exploring this implementation, you learned:

1. **MCP Transport Flexibility:** Same protocol, different transports
2. **Docker Integration:** Running MCP servers in containers
3. **stdio Communication:** JSON-RPC over stdin/stdout
4. **Process Lifecycle:** Container management with async context managers
5. **Security Patterns:** Isolation strategies for tool execution

---

## 🔄 Switching Between Transports

### To Use HTTP Transport (original):
```bash
git checkout main
python agent/app.py
# Requires: MCP server running separately
```

### To Use stdio Transport (this branch):
```bash
git checkout stdio-practice
python agent/app_stdio.py
# Requires: Docker running
```

**The rest of the code (DIAL client, models, prompts) works with both!**

---

## 📚 Additional Resources

- **MCP Specification:** [https://modelcontextprotocol.io](https://modelcontextprotocol.io)
- **MCP Docker Servers:** [https://github.com/orgs/modelcontextprotocol/packages](https://github.com/orgs/modelcontextprotocol/packages)
- **FastMCP Documentation:** [https://gofastmcp.com](https://gofastmcp.com)
- **DuckDuckGo MCP:** [https://github.com/modelcontextprotocol/servers/tree/main/src/duckduckgo](https://github.com/modelcontextprotocol/servers/tree/main/src/duckduckgo)

---

## 🎯 Next Steps

1. **Try Other MCP Servers:**
   - `mcp/github:latest` - GitHub API access
   - `mcp/filesystem:latest` - File operations
   - `mcp/sqlite:latest` - Database queries

2. **Build Your Own:**
   - Create custom MCP server in Docker
   - Expose as stdio transport
   - Use with this client

3. **Multi-Server Agent:**
   - Connect to multiple MCP servers
   - Combine tools from different sources
   - Build more capable agents

---

## ✅ Summary

This stdio implementation demonstrates:
- ✅ Docker container MCP servers
- ✅ stdio transport protocol
- ✅ DuckDuckGo web search integration
- ✅ Automatic container lifecycle management
- ✅ Same agent architecture, different transport

**The power of MCP: Write once, run with any transport!** 🚀

