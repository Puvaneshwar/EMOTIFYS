#!/usr/bin/env python
"""Verify environment and Flask app setup"""
import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 70)
print("ENVIRONMENT CONFIGURATION VERIFICATION")
print("=" * 70)

config = {
    "SPOTIFY_CLIENT_ID": os.environ.get("SPOTIFY_CLIENT_ID", "NOT SET"),
    "SPOTIFY_REDIRECT_URI": os.environ.get("SPOTIFY_REDIRECT_URI", "NOT SET"),
    "DATABASE_URL": os.environ.get("DATABASE_URL", "NOT SET"),
    "FLASK_SECRET_KEY": "SET" if os.environ.get("FLASK_SECRET_KEY") else "NOT SET",
    "TUNNEL_USER": os.environ.get("TUNNEL_USER", "NOT SET"),
    "TUNNEL_PASS": "SET" if os.environ.get("TUNNEL_PASS") else "NOT SET",
}

for key, value in config.items():
    status = "✓" if value != "NOT SET" else "✗"
    print(f"{status} {key}: {value}")

print("\n" + "=" * 70)

# Test Flask app creation
try:
    from app import create_app
    app = create_app()
    
    # Count routes
    callback_routes = [r for r in app.url_map.iter_rules() if 'callback' in r.rule.lower()]
    auth_routes = [r for r in app.url_map.iter_rules() if 'auth' in r.rule.lower()]
    
    print("FLASK APP VERIFICATION")
    print("=" * 70)
    print(f"✓ Flask app created successfully")
    print(f"✓ Total routes registered: {len(list(app.url_map.iter_rules()))}")
    print(f"✓ Auth-related routes: {len(auth_routes)}")
    print(f"✓ Callback routes: {len(callback_routes)}")
    print("\nCallback routes:")
    for route in callback_routes:
        methods = ', '.join(sorted([m for m in route.methods if m not in ['HEAD', 'OPTIONS']]))
        print(f"  - {route.rule} ({methods})")
    
    print("\n" + "=" * 70)
    print("READY TO START: python app.py")
    print("=" * 70)
    
except Exception as e:
    print(f"✗ Error creating Flask app: {e}")
    import traceback
    traceback.print_exc()
