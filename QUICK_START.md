# Quick Start Guide - Running Tests

## 🚀 Quick Launch Options

### Option 1: Using Python Launcher (Recommended - Cross-platform)
```bash
# Run HTTP-based MCP test (requires MCP server running)
python run_tests.py test.py

# Run stdio-based MCP test (DuckDuckGo)
python run_tests.py test_stdio.py
```

### Option 2: Using Shell Script (Linux/WSL)
```bash
# Make executable (first time only)
chmod +x run_tests.sh

# Run HTTP-based MCP test
./run_tests.sh test.py

# Run stdio-based MCP test
./run_tests.sh test_stdio.py
```

### Option 3: Using PowerShell Script (Windows)
```powershell
# Run HTTP-based MCP test
.\run_tests.ps1 test.py

# Run stdio-based MCP test
.\run_tests.ps1 test_stdio.py
```

### Option 4: Direct Python Execution
```bash
# Activate virtual environment first
source .venv/bin/activate  # Linux/WSL
# OR
.\.venv\Scripts\Activate.ps1  # Windows PowerShell

# Run tests
python test.py          # HTTP-based MCP
python test_stdio.py    # stdio-based MCP
```

## 📋 Prerequisites

1. **Python 3.11+** installed
2. **Docker** running (for User Service and stdio tests)
3. **DIAL API Key** (optional - defaults to test key if not set)

## 🔧 Setup (First Time)

### 1. Create Virtual Environment
```bash
python -m venv .venv
```

### 2. Activate Virtual Environment

**Linux/WSL:**
```bash
source .venv/bin/activate
```

**Windows PowerShell:**
```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```bash
# Install agent dependencies
pip install -r agent/requirements.txt

# Install MCP server dependencies
pip install -r mcp_server/requirements.txt
```

### 4. Set DIAL API Key (Optional)
```bash
# Linux/WSL
export DIAL_API_KEY='your-key-here'

# Windows PowerShell
$env:DIAL_API_KEY='your-key-here'
```

### 5. Start Docker Services
```bash
docker compose up -d
```

### 6. Start MCP Server (Required for test.py)
```bash
# In a separate terminal, activate venv and run:
python mcp_server/server.py
```

## 🧪 Running Tests

### Test 1: HTTP-based MCP (test.py)

**Prerequisites:**
- Docker services running (User Service)
- MCP server running on port 8005

**Test Cases:**
- ✅ Search Users by Name
- ✅ Get User by ID
- ✅ Search Users by Surname
- ✅ Add New User
- ✅ Find New User
- ✅ Update User
- ✅ Search by Gender
- ✅ Complex Search

**Run:**
```bash
# Using launcher
python run_tests.py test.py

# Or directly
python test.py
```

### Test 2: stdio-based MCP (test_stdio.py)

**Prerequisites:**
- Docker running (will pull mcp/duckduckgo:latest automatically)

**Test Cases:**
- ✅ Simple Search Query
- ✅ Current Events Search
- ✅ Technical Information
- ✅ Specific Information Query
- ✅ Multi-Step Reasoning

**Run:**
```bash
# Using launcher
python run_tests.py test_stdio.py

# Or directly
python test_stdio.py
```

## 🐛 Troubleshooting

### Virtual Environment Issues
```bash
# Recreate virtual environment
rm -rf .venv
python -m venv .venv
source .venv/bin/activate
pip install -r agent/requirements.txt
pip install -r mcp_server/requirements.txt
```

### Docker Services Not Running
```bash
# Check status
docker compose ps

# Start services
docker compose up -d

# Check logs
docker compose logs
```

### User Service Not Responding
```bash
# Check health
curl http://localhost:8041/health

# Restart service
docker compose restart userservice
```

### MCP Server Not Running (for test.py)
```bash
# Check if running
curl http://localhost:8005/health

# Start MCP server (in separate terminal)
source .venv/bin/activate
python mcp_server/server.py
```

### Docker Not Available (for test_stdio.py)
```bash
# Check Docker
docker ps

# Pull DuckDuckGo image manually
docker pull mcp/duckduckgo:latest
```

### DIAL API Key Issues
- Default key is used if not set
- To use custom key: `export DIAL_API_KEY='your-key'`
- Ensure you're connected to EPAM VPN for internal API access

## 📊 Expected Output

When tests run successfully, you should see:
- Test case titles with separators
- User queries
- Assistant responses
- Test summary with pass/fail counts
- Success rate percentage

## 🔍 WSL Terminal Command

To run tests from WSL terminal:

```bash
# Navigate to project
cd /mnt/c/Users/AndreyPopov/ai-dial-mcp-fundamentals

# Run HTTP-based test
./run_tests.sh test.py

# Run stdio-based test
./run_tests.sh test_stdio.py
```

Or using Python launcher:
```bash
cd /mnt/c/Users/AndreyPopov/ai-dial-mcp-fundamentals
python run_tests.py test.py
python run_tests.py test_stdio.py
```

## 📝 Manual Testing

For interactive testing:
```bash
python agent/app.py
```

## ⚠️ Important Notes

1. **test.py requires MCP server running** - Start `mcp_server/server.py` in a separate terminal
2. **test_stdio.py uses Docker** - Will automatically pull and run DuckDuckGo container
3. **Both tests are async** - Use `asyncio.run()` internally
4. **User deletion tests are excluded** - To avoid modifying the database

