#!/usr/bin/env python3
"""
Start Spotify Flask app + Cloudflare Tunnel together
Manages both processes and provides a clean shutdown interface
"""

import os
import sys
import subprocess
import signal
import time
from pathlib import Path
from threading import Thread
from dotenv import load_dotenv

# Load environment variables
ENV_FILE = Path(__file__).parent / ".env"
if ENV_FILE.exists():
    load_dotenv(ENV_FILE)

FLASK_PORT = int(os.environ.get("FLASK_PORT", 5000))
TUNNEL_CONFIG = Path(__file__).parent / ".cloudflare-tunnel-config.json"
TUNNEL_NAME = "spotify-dev-tunnel"

flask_process = None
tunnel_process = None

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    print("\n\n⏹ Shutting down...")
    terminate_processes()
    sys.exit(0)

def terminate_processes():
    """Kill both Flask and tunnel processes"""
    global flask_process, tunnel_process
    
    if tunnel_process:
        print("Stopping Cloudflare Tunnel...")
        try:
            tunnel_process.terminate()
            tunnel_process.wait(timeout=5)
        except:
            tunnel_process.kill()
    
    if flask_process:
        print("Stopping Flask app...")
        try:
            flask_process.terminate()
            flask_process.wait(timeout=5)
        except:
            flask_process.kill()

def start_flask():
    """Start Flask development server"""
    global flask_process
    print(f"\n🚀 Starting Flask app on http://localhost:{FLASK_PORT}...")
    flask_process = subprocess.Popen(
        [sys.executable, "app.py"],
        cwd=Path(__file__).parent,
        env={**os.environ, "FLASK_ENV": "development"}
    )
    return flask_process

def start_tunnel():
    """Start Cloudflare Tunnel"""
    global tunnel_process
    print(f"\n🌐 Starting Cloudflare Tunnel (spotify-dev.tunnels.cloudflare.com)...")
    print("   Ensure Flask is running before proceeding.\n")
    
    # Give Flask time to start
    time.sleep(3)
    
    tunnel_process = subprocess.Popen(
        ["wrangler", "tunnel", "run", "--config", str(TUNNEL_CONFIG)],
        cwd=Path(__file__).parent
    )
    return tunnel_process

def main():
    print("=" * 70)
    print("🎵 Spotify Flask App + Cloudflare Tunnel Launcher")
    print("=" * 70)
    
    # Check if setup is complete
    if not TUNNEL_CONFIG.exists():
        print("\n✗ Tunnel config not found!")
        print("  Run: python setup_tunnel.py")
        sys.exit(1)
    
    # Load and display current config
    env_vars = {}
    if ENV_FILE.exists():
        with open(ENV_FILE) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    env_vars[key] = val
    
    redirect_uri = env_vars.get("SPOTIFY_REDIRECT_URI", "(not configured)")
    client_id = env_vars.get("SPOTIFY_CLIENT_ID", "(not set)")
    
    print(f"\n📋 Configuration:")
    print(f"   Flask Port: {FLASK_PORT}")
    print(f"   Tunnel Domain: spotify-dev.tunnels.cloudflare.com")
    print(f"   Spotify Redirect URI: {redirect_uri}")
    print(f"   Spotify Client ID: {'*' * 8}...{client_id[-8:] if len(client_id) > 8 else client_id}")
    
    print(f"\n🎯 Service URLs:")
    print(f"   Local Flask: http://localhost:{FLASK_PORT}")
    print(f"   Tunneled: https://spotify-dev.tunnels.cloudflare.com")
    print(f"   Spotify Callback: {redirect_uri}")
    
    print(f"\n📌 Instructions:")
    print(f"   1. Make sure Flask is running on http://localhost:{FLASK_PORT}")
    print(f"   2. The tunnel will proxy requests to your local Flask app")
    print(f"   3. Press Ctrl+C to stop both processes")
    print(f"\n{'=' * 70}\n")
    
    # Register signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        # Start Flask
        flask_thread = Thread(target=start_flask, daemon=False)
        flask_thread.start()
        
        # Start Tunnel
        tunnel_thread = Thread(target=start_tunnel, daemon=False)
        tunnel_thread.start()
        
        # Wait for processes
        if flask_process:
            flask_process.wait()
        if tunnel_process:
            tunnel_process.wait()
            
    except KeyboardInterrupt:
        signal_handler(None, None)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        terminate_processes()
        sys.exit(1)

if __name__ == "__main__":
    main()
