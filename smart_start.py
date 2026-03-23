"""
Smart Start - Intelligent port management and auto-recovery
Automatically finds available ports and handles conflicts
"""
import subprocess
import socket
import sys
import time
import os
from pathlib import Path

def is_port_available(port):
    """Check if a port is available"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('localhost', port))
            return True
    except OSError:
        return False

def find_available_port(start_port=8501, end_port=8510):
    """Find the first available port in range"""
    for port in range(start_port, end_port + 1):
        if is_port_available(port):
            return port
    return None

def kill_streamlit_processes():
    """Kill any existing Streamlit processes"""
    try:
        if sys.platform == 'win32':
            subprocess.run(['taskkill', '/F', '/IM', 'streamlit.exe'], 
                         capture_output=True, check=False)
        else:
            subprocess.run(['pkill', '-f', 'streamlit'], 
                         capture_output=True, check=False)
        time.sleep(2)  # Wait for processes to terminate
        return True
    except Exception as e:
        print(f"Warning: Could not kill existing processes: {e}")
        return False

def check_venv():
    """Check if virtual environment exists and is activated"""
    venv_path = Path('.venv')
    if not venv_path.exists():
        print("❌ ERROR: Virtual environment not found!")
        print("Please run: python -m venv .venv")
        return False
    
    # Check if we're in the venv
    if sys.prefix == sys.base_prefix:
        print("⚠️  WARNING: Virtual environment not activated")
        print("Activating virtual environment...")
        if sys.platform == 'win32':
            activate_script = venv_path / 'Scripts' / 'activate.bat'
        else:
            activate_script = venv_path / 'bin' / 'activate'
        
        if not activate_script.exists():
            print("❌ ERROR: Activation script not found")
            return False
    
    return True

def check_requirements():
    """Check if required packages are installed"""
    try:
        import streamlit
        import pandas
        import plotly
        print("✅ Requirements OK")
        return True
    except ImportError as e:
        print(f"⚠️  Missing package: {e.name}")
        print("Installing requirements...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt', '--quiet'],
                         check=True)
            print("✅ Requirements installed")
            return True
        except subprocess.CalledProcessError:
            print("❌ ERROR: Failed to install requirements")
            return False

def start_streamlit(port):
    """Start Streamlit on specified port"""
    print(f"\n{'='*60}")
    print(f"  🚀 Starting AI Data Analyst Platform")
    print(f"  📍 URL: http://localhost:{port}")
    print(f"  🛑 Press Ctrl+C to stop")
    print(f"{'='*60}\n")
    
    # Set port as environment variable for OAuth redirect URI detection
    os.environ['STREAMLIT_SERVER_PORT'] = str(port)
    
    try:
        # Start Streamlit
        streamlit_path = Path('.venv') / 'Scripts' / 'streamlit.exe' if sys.platform == 'win32' else 'streamlit'
        
        cmd = [
            str(streamlit_path),
            'run',
            'app.py',
            '--server.port', str(port),
            '--server.headless', 'true',
            '--browser.gatherUsageStats', 'false'
        ]
        
        process = subprocess.Popen(cmd, env=os.environ.copy())
        process.wait()
        
    except KeyboardInterrupt:
        print("\n\n✅ Application stopped by user")
        return 0
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return 1

def main():
    """Main entry point"""
    print("="*60)
    print("AI Data Analyst Platform - Smart Start")
    print("="*60)
    print()
    
    # Step 1: Check virtual environment
    print("[1/5] Checking virtual environment...")
    if not check_venv():
        return 1
    
    # Step 2: Check requirements
    print("\n[2/5] Checking requirements...")
    if not check_requirements():
        return 1
    
    # Step 3: Kill existing processes
    print("\n[3/5] Checking for existing instances...")
    killed = kill_streamlit_processes()
    if killed:
        print("✅ Stopped existing instances")
    else:
        print("ℹ️  No existing instances found")
    
    # Step 4: Find available port
    print("\n[4/5] Finding available port...")
    port = find_available_port(8501, 8510)
    
    if port is None:
        print("❌ ERROR: No available ports found (8501-8510)")
        print("Please close some applications and try again.")
        return 1
    
    print(f"✅ Found available port: {port}")
    
    # Step 5: Start application
    print("\n[5/5] Starting application...")
    return start_streamlit(port)

if __name__ == '__main__':
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n✅ Stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
