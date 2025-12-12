# Cloudflare Tunnel Setup Guide for Spotify Flask App

## Overview

This guide helps you set up Cloudflare Tunnel to expose your local Flask Spotify app with a permanent HTTPS URL during development. This is essential for testing Spotify OAuth without deployment.

**Key Features:**
- ✅ Stable domain: `spotify-dev.tunnels.cloudflare.com` (doesn't change on restart)
- ✅ HTTPS-only for Spotify OAuth compliance
- ✅ Auto-manages both Flask and tunnel processes
- ✅ Supports custom port detection
- ✅ Secure callback URI configuration

---

## Prerequisites

1. **Node.js** (already installed: v22.17.1)
2. **npm** (already installed: 10.9.2)
3. **Python 3.8+** with `python-dotenv` installed
4. **Cloudflare Account** (free tier is fine)
5. **Spotify Developer App** with credentials

---

## Step 1: Get Cloudflare Credentials

1. Create a free [Cloudflare account](https://dash.cloudflare.com)
2. Add your domain to Cloudflare OR just use free tunnel (no domain needed)
3. No DNS configuration needed for development

---

## Step 2: Get Spotify Credentials

1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new application
3. Copy your:
   - **Client ID** → `SPOTIFY_CLIENT_ID` in `.env`
   - **Client Secret** → `SPOTIFY_CLIENT_SECRET` in `.env`
4. In app settings, add this redirect URI:
   ```
   https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback
   ```

---

## Step 3: Run Setup Script

### Option A: PowerShell (Recommended for Windows)
```powershell
.\setup.ps1
```

### Option B: Command Prompt
```cmd
setup.bat
```

### Option C: Python directly
```bash
python setup_tunnel.py
```

**What the setup does:**
1. ✅ Authenticates with Cloudflare (opens browser login)
2. ✅ Creates stable tunnel: `spotify-dev-tunnel`
3. ✅ Configures tunnel domain: `spotify-dev.tunnels.cloudflare.com`
4. ✅ Updates `.env` with redirect URI
5. ✅ Prompts for Spotify credentials (if missing)
6. ✅ Sets up `FLASK_SECRET_KEY`

---

## Step 4: Start the App

### Option A: PowerShell (Recommended)
```powershell
.\start_app.ps1
```

### Option B: Command Prompt
```cmd
start_app.bat
```

### Option C: Python directly
```bash
python start_tunnel.py
```

**What this does:**
- Starts Flask on `http://localhost:5000`
- Starts Cloudflare Tunnel (proxies to localhost)
- Provides HTTPS at `https://spotify-dev.tunnels.cloudflare.com`
- Shows live logs from both services

---

## Manual Setup (If Scripts Don't Work)

### 1. Install wrangler globally
```bash
npm install -g wrangler
```

### 2. Authenticate with Cloudflare
```bash
wrangler login
```
(Opens browser, sign in and authorize)

### 3. Create tunnel
```bash
wrangler tunnel create spotify-dev-tunnel
```

### 4. Start tunnel in one terminal
```bash
wrangler tunnel run --config .cloudflare-tunnel-config.json
```

### 5. Start Flask in another terminal
```bash
python app.py
```

---

## Configuration Files

### `.cloudflare-tunnel-config.json`
```json
{
  "tunnel": "spotify-dev-tunnel",
  "credentials-file": ".wrangler/cf-tunnel.json",
  "ingress": [
    {
      "hostname": "spotify-dev.tunnels.cloudflare.com",
      "service": "http://localhost:5000",
      "originRequest": {
        "connectTimeout": 60,
        "tlsTimeout": 60,
        "httpHostHeader": "localhost:5000"
      }
    },
    { "service": "http_status:404" }
  ]
}
```

### `.env` (Spotify & Flask config)
```env
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
SPOTIFY_REDIRECT_URI=https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback
FLASK_SECRET_KEY=your_secret_key
FLASK_PORT=5000
TUNNEL_USER=admin
TUNNEL_PASS=changeme123
```

---

## Testing the Setup

### 1. Verify Local Flask Works
```bash
curl http://localhost:5000
```
Should return HTML home page.

### 2. Verify Tunnel Works
```bash
curl https://spotify-dev.tunnels.cloudflare.com
```
Should return the same HTML.

### 3. Test Spotify Login Flow
1. Open browser: `https://spotify-dev.tunnels.cloudflare.com`
2. Click "Login with Spotify"
3. Should redirect to: `https://accounts.spotify.com/authorize?...`
4. After login, should redirect back to: `https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback`
5. Should create user session and redirect to dashboard

### 4. Debug Issues
- **"Connection refused"**: Flask not running on port 5000
- **"Tunnel domain not found"**: Run `wrangler tunnel create spotify-dev-tunnel` again
- **"Unsupported response type" from Spotify**: 
  - Check Redirect URI matches exactly in Spotify Dashboard
  - MUST be `https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback`
- **"Invalid client ID"**: Copy exact credentials from Spotify Dashboard

---

## Advanced: Custom Port

If Flask runs on a different port:

### Option 1: Set environment variable
```bash
$env:FLASK_PORT=3000
python start_tunnel.py
```

### Option 2: Edit `.cloudflare-tunnel-config.json`
Change all instances of `localhost:5000` to `localhost:YOUR_PORT`

### Option 3: Update `.env`
Add: `FLASK_PORT=3000`

---

## Troubleshooting

### "wrangler not found"
```bash
npm install -g wrangler
```

### "Tunnel already exists" error
This is fine! Reusing existing tunnel is good.

### Tunnel keeps disconnecting
1. Check internet connection
2. Try: `wrangler tunnel run --config .cloudflare-tunnel-config.json --log-level debug`
3. Check Cloudflare dashboard for account issues

### Spotify redirect keeps failing
1. Verify exact URI in Spotify Dashboard settings
2. Must be: `https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback`
3. NO trailing slash
4. NO extra parameters
5. HTTPS required (not HTTP)

### "Cookie too large" or session errors
- Probably not tunnel-related
- Check Flask session configuration in `app.py`

---

## What's Included

```
spotify/
├── setup_tunnel.py           # Setup script (detect port, create tunnel, update .env)
├── start_tunnel.py           # Combined launcher (Flask + Tunnel)
├── .cloudflare-tunnel-config.json   # Tunnel configuration
├── setup.bat / setup.ps1     # Windows quick-start scripts
├── start_app.bat / start_app.ps1    # Windows app launchers
├── .env                      # Environment variables (update with your credentials)
└── .wrangler/                # Tunnel credentials (auto-created after login)
```

---

## Security Notes

⚠️ **For Development Only:**
- Tunnel domain is **public** - anyone can access it
- Use `TUNNEL_USER` / `TUNNEL_PASS` for basic auth if needed
- **Do NOT** use real Spotify credentials in this guide; use test account
- **Do NOT** commit `.env` or `.wrangler/` to git

For production, use proper deployment services (Vercel, Railway, Heroku, etc.)

---

## Next Steps

1. ✅ Run `setup.ps1` or `setup.bat`
2. ✅ Enter your Spotify credentials
3. ✅ Run `start_app.ps1` or `start_app.bat`
4. ✅ Visit: `https://spotify-dev.tunnels.cloudflare.com`
5. ✅ Test Spotify login flow
6. ✅ Develop and test!

---

## Support

If you encounter issues:
1. Check tunnel status: `wrangler tunnel list`
2. View Flask logs in terminal
3. Check Cloudflare dashboard: https://dash.cloudflare.com
4. Test connectivity: `curl -v https://spotify-dev.tunnels.cloudflare.com`
