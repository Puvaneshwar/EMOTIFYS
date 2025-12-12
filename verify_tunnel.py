#!/usr/bin/env python3
"""
Verify Cloudflare Tunnel setup and diagnose issues
"""

import os
import sys
import socket
import subprocess
import json
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError

SCRIPT_DIR = Path(__file__).parent
ENV_FILE = SCRIPT_DIR / ".env"
TUNNEL_CONFIG = SCRIPT_DIR / ".cloudflare-tunnel-config.json"
DEFAULT_PORT = 5000

def check_flask_running(port):
    """Check if Flask is running on specified port"""
    print(f"\n🔍 Checking Flask on port {port}...")
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', port))
    sock.close()
    
    if result == 0:
        print(f"   ✅ Flask is running on http://localhost:{port}")
        return True
    else:
        print(f"   ❌ Flask NOT running on http://localhost:{port}")
        print(f"   💡 Start Flask with: python app.py")
        return False

def check_tunnel_installed():
    """Check if wrangler is installed"""
    print("\n🔍 Checking wrangler installation...")
    try:
        result = subprocess.run(["wrangler", "--version"], capture_output=True, text=True)
        print(f"   ✅ wrangler installed: {result.stdout.strip()}")
        return True
    except FileNotFoundError:
        print(f"   ❌ wrangler NOT installed")
        print(f"   💡 Install with: npm install -g wrangler")
        return False

def check_tunnel_auth():
    """Check if authenticated with Cloudflare"""
    print("\n🔍 Checking Cloudflare authentication...")
    creds_file = SCRIPT_DIR / ".wrangler" / "cf-tunnel.json"
    
    if creds_file.exists():
        print(f"   ✅ Cloudflare credentials found")
        return True
    else:
        print(f"   ❌ Cloudflare credentials NOT found")
        print(f"   💡 Authenticate with: wrangler login")
        return False

def check_tunnel_created():
    """Check if tunnel exists"""
    print("\n🔍 Checking Cloudflare Tunnel...")
    try:
        result = subprocess.run(
            ["wrangler", "tunnel", "list"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if "spotify-dev-tunnel" in result.stdout:
            print(f"   ✅ Tunnel 'spotify-dev-tunnel' exists")
            return True
        else:
            print(f"   ⚠ Tunnel 'spotify-dev-tunnel' NOT found")
            print(f"   💡 Create with: wrangler tunnel create spotify-dev-tunnel")
            print(f"\n   Available tunnels:")
            print(result.stdout)
            return False
    except Exception as e:
        print(f"   ⚠ Could not check tunnel: {e}")
        return False

def check_env_file():
    """Check .env file configuration"""
    print("\n🔍 Checking .env file...")
    
    if not ENV_FILE.exists():
        print(f"   ❌ .env file NOT found at {ENV_FILE}")
        print(f"   💡 Create with: python setup_tunnel.py")
        return False
    
    print(f"   ✅ .env file exists")
    
    # Load and check contents
    env_vars = {}
    with open(ENV_FILE) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                env_vars[key] = val
    
    required = ["SPOTIFY_CLIENT_ID", "SPOTIFY_REDIRECT_URI", "FLASK_SECRET_KEY"]
    missing = []
    
    for key in required:
        val = env_vars.get(key, "").strip()
        if not val or val == "":
            missing.append(key)
            print(f"   ❌ {key}: NOT SET")
        else:
            masked = "*" * (len(val) - 4) + val[-4:] if len(val) > 4 else "****"
            print(f"   ✅ {key}: {masked}")
    
    if missing:
        print(f"\n   💡 Set missing variables: python setup_tunnel.py")
        return False
    
    return True

def test_local_connection(port):
    """Test http://localhost:port"""
    print(f"\n🔍 Testing local connection on port {port}...")
    try:
        req = Request(f"http://localhost:{port}", headers={"User-Agent": "Python"})
        with urlopen(req, timeout=5) as response:
            print(f"   ✅ HTTP connection works")
            return True
    except URLError as e:
        print(f"   ❌ HTTP connection failed: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Connection error: {e}")
        return False

def test_tunnel_connection():
    """Test https://spotify-dev.tunnels.cloudflare.com"""
    print(f"\n🔍 Testing tunnel connection...")
    try:
        req = Request(
            "https://spotify-dev.tunnels.cloudflare.com",
            headers={"User-Agent": "Python"}
        )
        with urlopen(req, timeout=10) as response:
            print(f"   ✅ HTTPS tunnel connection works")
            return True
    except URLError as e:
        print(f"   ❌ HTTPS tunnel connection failed: {e}")
        print(f"   💡 Make sure tunnel is running: python start_tunnel.py")
        return False
    except Exception as e:
        print(f"   ❌ Connection error: {e}")
        print(f"   💡 Make sure tunnel is running and Flask is accessible")
        return False

def check_spotify_settings():
    """Verify Spotify configuration"""
    print(f"\n🔍 Checking Spotify configuration...")
    
    env_vars = {}
    with open(ENV_FILE) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                env_vars[key] = val
    
    redirect_uri = env_vars.get("SPOTIFY_REDIRECT_URI", "")
    
    if redirect_uri == "https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback":
        print(f"   ✅ Spotify Redirect URI is correct")
    else:
        print(f"   ⚠ Spotify Redirect URI may be incorrect:")
        print(f"      Current: {redirect_uri}")
        print(f"      Expected: https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback")
    
    print(f"\n   📋 Make sure Spotify Developer Dashboard has:")
    print(f"      Redirect URI: https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback")
    print(f"      (Go to: https://developer.spotify.com/dashboard -> Your App -> Redirect URIs)")

def main():
    print("=" * 70)
    print("🔧 Cloudflare Tunnel Setup Verification")
    print("=" * 70)
    
    port = int(os.environ.get("FLASK_PORT", DEFAULT_PORT))
    
    # Run checks
    results = {
        "Flask running": check_flask_running(port),
        "Wrangler installed": check_tunnel_installed(),
        "Cloudflare auth": check_tunnel_auth(),
        "Tunnel created": check_tunnel_created(),
        ".env configured": check_env_file(),
    }
    
    # Test connections if basics are OK
    if results["Flask running"]:
        results["Local connection"] = test_local_connection(port)
    
    if results["Tunnel created"]:
        results["Tunnel connection"] = test_tunnel_connection()
    
    check_spotify_settings()
    
    # Summary
    print("\n" + "=" * 70)
    print("📊 Summary")
    print("=" * 70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for check, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {check}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n✅ All checks passed! Your tunnel is ready to use.")
        print(f"\n🚀 Start the app with: python start_tunnel.py")
        print(f"   Or: python app.py (in one terminal) + wrangler tunnel run (in another)")
    else:
        print("\n⚠ Some checks failed. See above for fixes.")
        print("\n💡 Common issues:")
        print("   1. Flask not running? → python app.py")
        print("   2. Wrangler not installed? → npm install -g wrangler")
        print("   3. Not authenticated? → wrangler login")
        print("   4. Tunnel missing? → wrangler tunnel create spotify-dev-tunnel")
        print("   5. .env not configured? → python setup_tunnel.py")

if __name__ == "__main__":
    main()
