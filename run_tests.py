#!/usr/bin/env python3
"""
Launcher script for test.py and test_stdio.py
Handles environment setup and runs the test suite
"""
import os
import sys
import subprocess
from pathlib import Path

def check_virtual_env():
    """Check if virtual environment exists, create if not"""
    venv_path = Path(__file__).parent / ".venv"
    if not venv_path.exists():
        print("⚠️  Virtual environment not found. Creating...")
        subprocess.run([sys.executable, "-m", "venv", str(venv_path)], check=True)
        print("✅ Virtual environment created")
    return venv_path

def install_dependencies():
    """Install project dependencies"""
    print("📥 Installing dependencies...")
    subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], check=True)
    
    # Install agent dependencies
    agent_reqs = Path(__file__).parent / "agent" / "requirements.txt"
    if agent_reqs.exists():
        print("   Installing agent dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(agent_reqs)], check=True)
    
    # Install MCP server dependencies
    mcp_reqs = Path(__file__).parent / "mcp_server" / "requirements.txt"
    if mcp_reqs.exists():
        print("   Installing MCP server dependencies...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(mcp_reqs)], check=True)
    
    print("✅ Dependencies installed")

def check_docker_services():
    """Check if Docker services are running"""
    print("🐳 Checking Docker services...")
    try:
        result = subprocess.run(
            ["docker", "compose", "ps"],
            capture_output=True,
            text=True,
            check=True
        )
        if "Up" in result.stdout:
            print("✅ Docker services are running")
            return True
        else:
            print("⚠️  Docker services may not be running")
            return False
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("⚠️  Docker not available or services not running")
        return False

def start_docker_services():
    """Start Docker services"""
    print("🚀 Starting Docker services...")
    try:
        subprocess.run(["docker", "compose", "up", "-d"], check=True)
        print("⏳ Waiting 10 seconds for services to initialize...")
        import time
        time.sleep(10)
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to start Docker services")
        return False

def check_user_service():
    """Check if User Service is healthy"""
    print("🏥 Checking User Service health...")
    try:
        import requests
        response = requests.get("http://localhost:8041/health", timeout=2)
        if response.status_code == 200:
            print("✅ User Service is healthy")
            return True
    except Exception:
        pass
    
    print("⚠️  User Service may not be ready yet")
    print("   Waiting additional 10 seconds...")
    import time
    time.sleep(10)
    return False

def check_mcp_server():
    """Check if MCP server is running"""
    print("🔍 Checking MCP server...")
    try:
        import requests
        response = requests.get("http://localhost:8005/health", timeout=2)
        if response.status_code == 200:
            print("✅ MCP server is running")
            return True
    except Exception:
        pass
    
    print("⚠️  MCP server is not running on port 8005")
    print("\n   To start MCP server:")
    print("   1. Activate virtual environment")
    print("   2. Run: python mcp_server/server.py")
    print("   3. Keep it running in a separate terminal")
    print()
    response = input("   Continue anyway? (y/n): ")
    return response.lower() == 'y'

def main():
    """Main launcher function"""
    import argparse
    parser = argparse.ArgumentParser(description="Launch MCP Fundamentals test suite")
    parser.add_argument(
        "test_file",
        nargs="?",
        default="test.py",
        choices=["test.py", "test_stdio.py"],
        help="Test file to run (default: test.py)"
    )
    args = parser.parse_args()
    
    print("🚀 Launching MCP Fundamentals Test Suite")
    print("=" * 50)
    print(f"Test file: {args.test_file}")
    print()
    
    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)
    
    # Check virtual environment
    venv_path = check_virtual_env()
    
    # Determine Python executable (use venv if available)
    if venv_path.exists():
        if sys.platform == "win32":
            python_exe = venv_path / "Scripts" / "python.exe"
        else:
            python_exe = venv_path / "bin" / "python"
        
        if python_exe.exists():
            python_cmd = str(python_exe)
        else:
            python_cmd = sys.executable
    else:
        python_cmd = sys.executable
    
    # Install dependencies
    install_dependencies()
    
    # Check DIAL_API_KEY
    if not os.getenv("DIAL_API_KEY"):
        print("⚠️  DIAL_API_KEY not set. Using default from test file")
        print("   To set: export DIAL_API_KEY='your-key-here'")
    else:
        print("✅ DIAL_API_KEY is set")
    
    # Check Docker services
    if not check_docker_services():
        if input("Start Docker services? (y/n): ").lower() == 'y':
            if not start_docker_services():
                print("❌ Cannot proceed without Docker services")
                sys.exit(1)
        else:
            print("⚠️  Proceeding without Docker services (tests may fail)")
    
    # For test.py, check User Service and MCP server
    if args.test_file == "test.py":
        check_user_service()
        if not check_mcp_server():
            print("❌ Cannot proceed without MCP server")
            sys.exit(1)
    
    # For test_stdio.py, just check Docker
    if args.test_file == "test_stdio.py":
        try:
            subprocess.run(["docker", "ps"], check=True, capture_output=True)
            print("✅ Docker is available")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Docker is not available or not running")
            sys.exit(1)
    
    # Run tests
    print("\n🧪 Running test suite...")
    print("=" * 50)
    
    try:
        subprocess.run([python_cmd, args.test_file], check=True)
        print("\n✅ Test suite completed!")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Test suite failed with exit code {e.returncode}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n⚠️  Test suite interrupted by user")
        sys.exit(1)

if __name__ == "__main__":
    main()

