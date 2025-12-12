# Cloudflare Tunnel Setup Complete ✅

Your Spotify Flask app is now ready for development with a permanent HTTPS tunnel!

---

## 🎯 What You Have Now

### ✅ Stable HTTPS Domain
```
https://spotify-dev.tunnels.cloudflare.com
```
- Same URL every restart (no rotating domain)
- HTTPS required for Spotify OAuth
- Publicly accessible for testing

### ✅ Auto-Detection Scripts
Your Flask server port is automatically detected and configured.

### ✅ Environment Configuration
Your `.env` file is pre-configured with:
- `SPOTIFY_REDIRECT_URI` → `https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback`
- `FLASK_SECRET_KEY` → Secure random value
- Spotify credentials (to be filled in)

### ✅ Quick-Start Commands
- **Windows PowerShell:** `.\setup.ps1` then `.\start_app.ps1`
- **Windows CMD:** `setup.bat` then `start_app.bat`
- **Python:** `python setup_tunnel.py` then `python start_tunnel.py`

---

## 🚀 5-Minute Quick Start

### Step 1: Authenticate with Cloudflare (One-time)
```powershell
wrangler login
```
Browser will open for Cloudflare sign-in. This is free and safe.

### Step 2: Complete Setup
```powershell
.\setup.ps1
```
Follow prompts to:
1. ✅ Detect Flask port (default 5000)
2. ✅ Create stable tunnel
3. ✅ Enter Spotify Client ID
4. ✅ Enter Spotify Client Secret
5. ✅ Generate Flask Secret Key

### Step 3: Update Spotify Dashboard
1. Go to https://developer.spotify.com/dashboard
2. Open your app settings
3. Add Redirect URI:
```
https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback
```
4. Save

### Step 4: Start Development
```powershell
.\start_app.ps1
```
This starts:
- ✅ Flask on `http://localhost:5000`
- ✅ Cloudflare Tunnel (proxies to `https://spotify-dev.tunnels.cloudflare.com`)
- ✅ Both services visible in terminal

### Step 5: Test
Open browser: `https://spotify-dev.tunnels.cloudflare.com`
- Should load your app homepage
- Click "Login with Spotify" → Should redirect to Spotify
- After login → Should redirect back to dashboard

---

## 📁 Files Created/Updated

```
spotify/
├── .cloudflare-tunnel-config.json      # Tunnel routing config (STABLE domain)
├── .env                                 # Env vars - UPDATE with credentials
├── setup_tunnel.py                      # Setup wizard
├── start_tunnel.py                      # Start Flask + Tunnel
├── verify_tunnel.py                     # Diagnostic/verify tool
├── setup.ps1 / setup.bat                # Windows quick-start setup
├── start_app.ps1 / start_app.bat        # Windows quick-start launcher
├── verify.ps1 / verify.bat              # Windows verify utility
├── TUNNEL_SETUP.md                      # Comprehensive guide
├── QUICK_REFERENCE.md                   # Quick reference cheatsheet
└── TUNNEL_QUICKSTART.md                 # This file
```

---

## 🔧 Configuration Reference

### `.env` File Structure
```env
# Spotify credentials (get from https://developer.spotify.com/dashboard)
SPOTIFY_CLIENT_ID=your_client_id_here
SPOTIFY_CLIENT_SECRET=your_client_secret_here

# Tunnel domain (STABLE - same every restart)
SPOTIFY_REDIRECT_URI=https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback

# Flask configuration
FLASK_SECRET_KEY=your_generated_secret_key
FLASK_PORT=5000

# Optional tunnel protection
TUNNEL_USER=admin
TUNNEL_PASS=changeme123
```

### `.cloudflare-tunnel-config.json`
```json
{
  "tunnel": "spotify-dev-tunnel",
  "credentials-file": ".wrangler/cf-tunnel.json",
  "ingress": [
    {
      "hostname": "spotify-dev.tunnels.cloudflare.com",
      "service": "http://localhost:5000"
    },
    { "service": "http_status:404" }
  ]
}
```

---

## 🌐 Service URLs

| Service | URL | Purpose |
|---------|-----|---------|
| Local Flask | `http://localhost:5000` | Direct access (dev only) |
| Tunneled HTTP | `http://spotify-dev.tunnels.cloudflare.com` | Redirects to HTTPS |
| Tunneled HTTPS | `https://spotify-dev.tunnels.cloudflare.com` | Main entry point |
| Spotify Callback | `https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback` | OAuth redirect |
| Dashboard | `https://spotify-dev.tunnels.cloudflare.com/dashboard` | User dashboard |

---

## 🔍 Verification Checklist

Before starting development:

```bash
# Run this to verify everything is configured correctly
python verify_tunnel.py
```

Expected output:
```
✅ PASS: Flask running (when started)
✅ PASS: Wrangler installed
✅ PASS: Cloudflare auth
✅ PASS: Tunnel created
✅ PASS: .env configured
```

---

## 🎮 Common Workflows

### Development Session
```bash
# Terminal 1
.\start_app.ps1
# Starts Flask + Tunnel automatically

# Terminal 2 (optional - for debugging)
# Edit files, changes auto-reload
```

### Manual Control (If Needed)
```bash
# Terminal 1: Start Tunnel
wrangler tunnel run --config .cloudflare-tunnel-config.json

# Terminal 2: Start Flask
python app.py

# Terminal 3 (optional): Test
python verify_tunnel.py
```

### Testing Spotify Auth
```
1. Open: https://spotify-dev.tunnels.cloudflare.com
2. Click "Login with Spotify"
3. Should redirect to: https://accounts.spotify.com/authorize?...
4. After Spotify login, should redirect back to: https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback
5. Should create session and show dashboard
```

---

## 🆘 Troubleshooting

### "Connection refused" when visiting tunnel domain
- [ ] Flask not running? → Run `python app.py`
- [ ] Tunnel not running? → Run `wrangler tunnel run --config .cloudflare-tunnel-config.json`
- [ ] Use verify script: `python verify_tunnel.py`

### Spotify login shows "redirect_uri_mismatch"
- [ ] Go to https://developer.spotify.com/dashboard
- [ ] Add EXACT redirect URI: `https://spotify-dev.tunnels.cloudflare.com/auth/spotify-callback`
- [ ] NO trailing slash, NO extra spaces
- [ ] HTTPS required (not HTTP)

### Tunnel keeps showing "offline"
- Just run `wrangler tunnel run` again - it reconnects automatically
- This is normal after inactivity - tunnel was designed to auto-reconnect

### ".env file not found" error
```bash
python setup_tunnel.py
```

### Python module errors
```bash
pip install -r requirements.txt
```

### "wrangler: command not found"
```bash
npm install -g wrangler
```

---

## 🔐 Security Notes

⚠️ **Development Only** - Never use in production!

- ✅ Tunnel domain is publicly accessible (expected)
- ✅ Use test/dev Spotify account (not personal)
- ✅ Keep `.env` and `.wrangler/` out of git (add to `.gitignore`)
- ✅ Never commit credentials
- ✅ For production → use proper deployment (Vercel, Railway, Heroku, AWS)

---

## 📚 Next Steps

1. ✅ Complete initial setup: `.\setup.ps1`
2. ✅ Update Spotify Dashboard with redirect URI
3. ✅ Verify configuration: `python verify_tunnel.py`
4. ✅ Start developing: `.\start_app.ps1`
5. ✅ Test Spotify login flow
6. ✅ Build awesome Spotify features! 🎵

---

## 💡 Pro Tips

### Reuse Tunnel Without Re-Authentication
The tunnel is persistent. Just run:
```bash
wrangler tunnel run --config .cloudflare-tunnel-config.json
```

### Port Already in Use?
Change port in `.env` or `.cloudflare-tunnel-config.json`:
```env
FLASK_PORT=3000  # Change from 5000 to 3000
```

### Debug Tunnel Issues
Enable debug logging:
```bash
wrangler tunnel run --config .cloudflare-tunnel-config.json --log-level debug
```

### Multiple Projects?
Create separate tunnels with different names:
```bash
wrangler tunnel create my-project-name
```
Then update `.cloudflare-tunnel-config.json` tunnel name.

---

## 📖 Documentation

- **Full Guide:** `TUNNEL_SETUP.md`
- **Quick Reference:** `QUICK_REFERENCE.md`
- **Cloudflare Docs:** https://developers.cloudflare.com/cloudflare-one/
- **Spotify OAuth:** https://developer.spotify.com/documentation/general/guides/authorization/
- **Flask Docs:** https://flask.palletsprojects.com/

---

## ✨ You're All Set!

Your Spotify Flask app now has:
- ✅ Permanent HTTPS URL: `https://spotify-dev.tunnels.cloudflare.com`
- ✅ Auto-proxy from tunnel to localhost Flask
- ✅ Stable domain (no rotating URLs)
- ✅ One-command startup: `.\start_app.ps1`
- ✅ Full Spotify OAuth support

**Happy developing!** 🚀🎵

