#!/usr/bin/env python3
"""
Cloudflare Tunnel setup helper for Spotify Flask app.
This script:
1. Detects the Flask server port
2. Creates a stable Cloudflare Tunnel
3. Updates .env with the tunnel domain
4. Provides instructions for Spotify app configuration
"""

import os
import sys
import json
import socket
import subprocess
import time
import re
from pathlib import Path
from dotenv import load_dotenv, dotenv_values

SCRIPT_DIR = Path(__file__).parent
ENV_FILE = SCRIPT_DIR / ".env"
TUNNEL_CONFIG = SCRIPT_DIR / ".cloudflare-tunnel-config.json"
TUNNEL_NAME = "spotify-dev-tunnel"
DEFAULT_PORT = 5000

def find_flask_port():
    """Detect if Flask is running and on which port."""
    port = int(os.environ.get("FLASK_PORT", DEFAULT_PORT))
    
    # Check if port is in use
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', port))
    sock.close()
    
    if result == 0:
        print(f"✓ Flask detected running on port {port}")
        return port
    else:
        print(f"⚠ No server detected on port {port}. Using {port} as configured port.")
        return port

def load_env_vars():
    """Load current environment variables from .env file."""
    if ENV_FILE.exists():
        return dotenv_values(ENV_FILE)
    return {}

def save_env_var(key, value):
    """Update or add an environment variable to .env file."""
    if not ENV_FILE.exists():
        ENV_FILE.write_text("")
    
    content = ENV_FILE.read_text()
    
    # Pattern to match existing variable
    pattern = rf"^{key}=.*$"
    new_line = f"{key}={value}"
    
    if re.search(pattern, content, re.MULTILINE):
        content = re.sub(pattern, new_line, content, flags=re.MULTILINE)
    else:
        if content and not content.endswith("\n"):
            content += "\n"
        content += new_line + "\n"
    
    ENV_FILE.write_text(content)
    print(f"✓ Updated .env: {key}={value}")

def authenticate_tunnel():
    """Authenticate with Cloudflare. Follow the prompts."""
    print("\n🔐 Authenticating with Cloudflare...")
    print("Your browser will open. Sign in to your Cloudflare account and authorize access.")
    try:
        subprocess.run(["wrangler", "login"], check=True)
        print("✓ Cloudflare authentication successful")
        return True
    except subprocess.CalledProcessError:
        print("✗ Cloudflare authentication failed")
        return False

def create_stable_tunnel(port):
    """Create or reuse a stable Cloudflare Tunnel."""
    print(f"\n🌐 Setting up Cloudflare Tunnel for localhost:{port}...")
    
    # Create tunnel
    print(f"Creating tunnel '{TUNNEL_NAME}'...")
    try:
        result = subprocess.run(
            ["wrangler", "tunnel", "create", TUNNEL_NAME],
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode == 0:
            print(f"✓ Tunnel created: {TUNNEL_NAME}")
        elif "already exists" in result.stderr or "already exists" in result.stdout:
            print(f"✓ Tunnel already exists: {TUNNEL_NAME}")
        else:
            print(f"⚠ Tunnel creation message: {result.stderr or result.stdout}")
    except Exception as e:
        print(f"⚠ Error creating tunnel: {e}")
    
    time.sleep(1)
    
    # Update tunnel config
    print("Updating tunnel configuration...")
    config = {
        "tunnel": TUNNEL_NAME,
        "credentials-file": ".wrangler/cf-tunnel.json",
        "ingress": [
            {
                "hostname": "spotify-dev.tunnels.cloudflare.com",
                "service": f"http://localhost:{port}",
                "originRequest": {
                    "connectTimeout": 60,
                    "tlsTimeout": 60,
                    "tcpKeepAlive": 60,
                    "httpHostHeader": f"localhost:{port}"
                }
            },
            {"service": "http_status:404"}
        ]
    }
    
    TUNNEL_CONFIG.write_text(json.dumps(config, indent=2))
    print("✓ Tunnel config updated")
    
    # Get tunnel URL
    tunnel_url = "spotify-dev.tunnels.cloudflare.com"
    return tunnel_url

def verify_tunnel_status():
    """Check if tunnel is running properly."""
    print("\n✓ To test the tunnel, run: wrangler tunnel run --config .cloudflare-tunnel-config.json")
    print("  This will start listening on your configured domain while Flask runs on localhost.")

def configure_spotify_redirect_uri(tunnel_domain):
    """Update Spotify redirect URI in .env file."""
    redirect_uri = f"https://{tunnel_domain}/auth/spotify-callback"
    save_env_var("SPOTIFY_REDIRECT_URI", redirect_uri)
    return redirect_uri

def get_spotify_credentials():
    """Prompt for Spotify credentials if not set."""
    env_vars = load_env_vars()
    
    client_id = env_vars.get("SPOTIFY_CLIENT_ID", "").strip()
    client_secret = env_vars.get("SPOTIFY_CLIENT_SECRET", "").strip()
    flask_secret = env_vars.get("FLASK_SECRET_KEY", "").strip()
    
    if not client_id or client_id == "":
        print("\n🎵 Spotify Configuration:")
        print("Get these from: https://developer.spotify.com/dashboard")
        client_id = input("Enter SPOTIFY_CLIENT_ID: ").strip()
        if client_id:
            save_env_var("SPOTIFY_CLIENT_ID", client_id)
    
    if not client_secret or client_secret == "":
        client_secret = input("Enter SPOTIFY_CLIENT_SECRET: ").strip()
        if client_secret:
            save_env_var("SPOTIFY_CLIENT_SECRET", client_secret)
    
    if not flask_secret or flask_secret == "":
        flask_secret = input("Enter FLASK_SECRET_KEY (or press Enter to generate): ").strip()
        if not flask_secret:
            import secrets
            flask_secret = secrets.token_urlsafe(32)
            print(f"Generated: {flask_secret}")
        save_env_var("FLASK_SECRET_KEY", flask_secret)
    
    return client_id, client_secret, flask_secret

def main():
    print("=" * 60)
    print("🚀 Cloudflare Tunnel Setup for Spotify Flask App")
    print("=" * 60)
    
    # Step 1: Detect Flask port
    port = find_flask_port()
    
    # Step 2: Authenticate with Cloudflare
    if not authenticate_tunnel():
        sys.exit(1)
    
    # Step 3: Create tunnel
    tunnel_domain = create_stable_tunnel(port)
    
    # Step 4: Configure Spotify redirect URI
    redirect_uri = configure_spotify_redirect_uri(tunnel_domain)
    
    # Step 5: Get Spotify credentials
    print("\n" + "=" * 60)
    client_id, client_secret, flask_secret = get_spotify_credentials()
    
    # Summary
    print("\n" + "=" * 60)
    print("✓ SETUP COMPLETE!")
    print("=" * 60)
    print(f"\nYour tunnel domain: {tunnel_domain}")
    print(f"Spotify Redirect URI: {redirect_uri}")
    print(f"\nFlask Port: {port}")
    print(f"Spotify Client ID: {'*' * (len(client_id) - 4) + client_id[-4:] if client_id else '(not set)'}")
    
    print("\n📋 NEXT STEPS:")
    print("=" * 60)
    print("\n1. Update your Spotify Developer Dashboard:")
    print(f"   - Go to https://developer.spotify.com/dashboard")
    print(f"   - Set Redirect URI to: {redirect_uri}")
    
    print("\n2. Start Flask app:")
    print(f"   - Run: python app.py")
    print(f"   - Should run on http://localhost:{port}")
    
    print("\n3. In another terminal, start the Cloudflare Tunnel:")
    print(f"   - Run: wrangler tunnel run --config .cloudflare-tunnel-config.json")
    
    print("\n4. Test the tunnel:")
    print(f"   - Visit: https://{tunnel_domain}")
    print(f"   - Test Spotify login: https://{tunnel_domain}/login")
    
    print("\n5. Or use the provided startup script:")
    print(f"   - Run: python start_tunnel.py")
    print(f"   - This will manage both Flask and tunnel for you")
    
    print("\n💡 TROUBLESHOOTING:")
    print("=" * 60)
    if client_id and client_id.startswith("3dc12a8b6bdb44b9bf576224b8c42e1d"):
        print("⚠ WARNING: Using placeholder Spotify Client ID!")
        print("  Get your real credentials from: https://developer.spotify.com/dashboard")

if __name__ == "__main__":
    main()
