# Quick Reference Guide

## 🚀 Quick Start (Copy & Paste)

### First Time Setup
```powershell
# 1. Run setup
.\setup.ps1

# 2. Follow prompts to enter Spotify credentials
#    - Go to https://developer.spotify.com/dashboard if you don't have them
```

### Start Development
```powershell
# Run this every time you want to develop
.\start_app.ps1
```

---

## 📋 What You Now Have

### Configuration Files Created
- ✅ `.cloudflare-tunnel-config.json` - Tunnel proxy settings
- ✅ `.env` - Environment variables (updated with tunnel domain)
- ✅ `.wrangler/cf-tunnel.json` - Cloudflare credentials (auto-created after login)

### Python Scripts
- ✅ `setup_tunnel.py` - Initial setup and configuration
- ✅ `start_tunnel.py` - Combined Flask + Tunnel launcher
- ✅ `verify_tunnel.py` - Diagnostic tool

### Windows Scripts
- ✅ `setup.bat` / `setup.ps1` - Run setup
- ✅ `start_app.bat` / `start_app.ps1` - Start development
- ✅ `verify.bat` - Verify setup

### Documentation
- ✅ `TUNNEL_SETUP.md` - Comprehensive guide
- ✅ `QUICK_REFERENCE.md` - This file

---

## 🔗 Your Tunnel Domain

**Stable HTTPS URL:** `https://spotify-dev.tunnels.cloudflare.com`

This domain will be the same every time you restart the tunnel (no rotating URLs).

### Endpoints
| Service | URL |
|---------|-----|
| Local Flask | `http://localhost:5000` |
| Tunneled (HTTPS) | `https://spotify-dev.tunnels.cloudflare.com` |
| Spotify Callback | `https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback` |
| Login | `https://spotify-dev.tunnels.cloudflare.com/login` |
| Dashboard | `https://spotify-dev.tunnels.cloudflare.com/dashboard` |

---

## 🎯 Typical Workflow

### Terminal 1: Start Services (Auto-managed)
```powershell
.\start_app.ps1
# This starts both Flask and Tunnel
# Logs from both will appear here
# Press Ctrl+C to stop both
```

### Terminal 2: Develop/Debug
```bash
# Edit your Python files
# Changes auto-reload (Flask debug mode is on)
```

### Browser: Test
```
1. Open: https://spotify-dev.tunnels.cloudflare.com
2. Click "Login with Spotify"
3. Verify redirect works
4. Check dashboard loads
```

---

## 🔧 Manual Control (If Needed)

### Terminal 1: Start Tunnel
```bash
wrangler tunnel run --config .cloudflare-tunnel-config.json
```

### Terminal 2: Start Flask
```bash
python app.py
```

### Verify Everything Works
```bash
python verify_tunnel.py
```

---

## 🆘 Troubleshooting

### "The tunnel URL keeps rotating"
✅ **FIXED** - You're now using stable named tunnel: `spotify-dev.tunnels.cloudflare.com`

### "Spotify login fails with 'redirect_uri_mismatch'"
1. Go to https://developer.spotify.com/dashboard
2. Open your app settings
3. Add Redirect URI: `https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback`
4. Must match **exactly** - no extra spaces, no trailing slash

### "Connection refused" errors
- Flask not running? → Run `python app.py` in another terminal
- Tunnel not running? → Run `wrangler tunnel run --config .cloudflare-tunnel-config.json`

### "ModuleNotFoundError: No module named 'flask'"
```bash
pip install -r requirements.txt
```

### "wrangler: command not found"
```bash
npm install -g wrangler
```

### Cloudflare shows "tunnel offline"
- Just run `wrangler tunnel run` again - it will reconnect
- Tunnel periodically disconnects after inactivity - normal behavior

---

## 📊 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Internet                              │
│                                                              │
│  Spotify API ←→ Your Browser ←→ Cloudflare Tunnel          │
│                                                              │
│                   https://spotify-dev.                       │
│                    tunnels.cloudflare.com                    │
│                                                              │
└────────────────────────┬────────────────────────────────────┘
                         │
                    Tunnel (HTTPS)
                         │
                         ▼
        ┌────────────────────────────────┐
        │   Cloudflare Tunnel Service    │
        │   (Runs locally on your PC)    │
        └────────────┬───────────────────┘
                     │
            localhost (HTTP)
                     │
        ┌────────────▼───────────────────┐
        │     Flask App                  │
        │   (http://localhost:5000)      │
        │   - Routes                     │
        │   - Auth                       │
        │   - Database                   │
        └────────────────────────────────┘
```

---

## 🔐 Security

- ✅ Only for **development** - not secure for production
- ✅ Tunnel domain is publicly accessible (but hard to guess)
- ✅ Use HTTPS for all operations
- ✅ Credentials in `.env` - **never commit to git**
- ✅ `.wrangler/` folder - **never commit to git**

For production, deploy to:
- Vercel (serverless)
- Railway.app
- Heroku
- AWS/Google Cloud

---

## 📚 More Information

- Cloudflare Tunnel Docs: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/
- Spotify OAuth: https://developer.spotify.com/documentation/general/guides/authorization/
- Flask Docs: https://flask.palletsprojects.com/
- Wrangler CLI: https://developers.cloudflare.com/workers/wrangler/

---

## ✅ Checklist

Before you start developing:

- [ ] Run `.\setup.ps1` and complete setup
- [ ] Entered your Spotify Client ID
- [ ] Entered your Spotify Client Secret
- [ ] Added Redirect URI to Spotify Dashboard
- [ ] Run `python verify_tunnel.py` - all green
- [ ] Run `.\start_app.ps1` - both Flask and Tunnel start
- [ ] Visit `https://spotify-dev.tunnels.cloudflare.com` in browser
- [ ] Test Spotify login flow

You're ready to develop! 🎉

