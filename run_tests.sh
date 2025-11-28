#!/bin/bash

# Launch script for test.py and test_stdio.py
# Usage: ./run_tests.sh [test|test_stdio]

set -e

TEST_FILE="${1:-test.py}"

echo "🚀 Launching MCP Fundamentals Test Suite"
echo "=========================================="
echo "Test file: $TEST_FILE"
echo ""

# Navigate to project directory
cd "$(dirname "$0")" || exit 1

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "⚠️  Virtual environment not found. Creating..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source .venv/bin/activate

# Install/upgrade dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip

# Install agent dependencies
if [ -f "agent/requirements.txt" ]; then
    echo "   Installing agent dependencies..."
    pip install -r agent/requirements.txt
fi

# Install MCP server dependencies
if [ -f "mcp_server/requirements.txt" ]; then
    echo "   Installing MCP server dependencies..."
    pip install -r mcp_server/requirements.txt
fi

# Check if DIAL_API_KEY is set
if [ -z "$DIAL_API_KEY" ]; then
    echo "⚠️  DIAL_API_KEY not set. Using default from test file"
    echo "   To set: export DIAL_API_KEY='your-key-here'"
else
    echo "✅ DIAL_API_KEY is set"
fi

# Check Docker services
echo "🐳 Checking Docker services..."
if docker compose ps | grep -q "Up"; then
    echo "✅ Docker services are running"
else
    echo "⚠️  Docker services may not be running"
    echo "   Starting Docker services..."
    docker compose up -d
    echo "   Waiting 10 seconds for services to initialize..."
    sleep 10
fi

# Check User Service health
if [ "$TEST_FILE" = "test.py" ]; then
    echo "🏥 Checking User Service health..."
    if curl -s http://localhost:8041/health > /dev/null 2>&1; then
        echo "✅ User Service is healthy"
    else
        echo "⚠️  User Service may not be ready yet"
        echo "   Waiting additional 10 seconds..."
        sleep 10
    fi
    
    # Check if MCP server is running
    echo "🔍 Checking MCP server..."
    if curl -s http://localhost:8005/health > /dev/null 2>&1; then
        echo "✅ MCP server is running"
    else
        echo "⚠️  MCP server is not running on port 8005"
        echo ""
        echo "   To start MCP server:"
        echo "   1. Activate virtual environment: source .venv/bin/activate"
        echo "   2. Run: python mcp_server/server.py"
        echo "   3. Keep it running in a separate terminal"
        echo ""
        read -p "   Continue anyway? (y/n): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            echo "❌ Exiting. Please start MCP server first."
            exit 1
        fi
    fi
fi

# For test_stdio.py, check Docker is available
if [ "$TEST_FILE" = "test_stdio.py" ]; then
    echo "🐳 Checking Docker availability..."
    if docker ps > /dev/null 2>&1; then
        echo "✅ Docker is available"
    else
        echo "❌ Docker is not available or not running"
        exit 1
    fi
fi

# Run tests
echo ""
echo "🧪 Running test suite: $TEST_FILE"
echo "=============================================="
python "$TEST_FILE"

echo ""
echo "✅ Test suite completed!"

