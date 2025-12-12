# QUICK START - SPOTIFY OAUTH CALLBACK

## TL;DR - 3 Steps to Test Locally

### 1. Start Flask
```bash
python app.py
```

### 2. Open Browser
```
http://127.0.0.1:5000/login
```

### 3. Authorize with Spotify
- Click "Agree"
- Redirect to `/callback?code=...`
- Tokens exchanged
- Redirect to `/dashboard`
- Done! 🎵

---

## What Your App Does

```
/login 
  ↓ (generates code_verifier)
Spotify Auth Page 
  ↓ (user clicks "Agree")
Spotify redirects with code
  ↓
http://127.0.0.1:5000/callback?code=XXX
  ↓ (exchanges code for tokens)
Tokens saved to database
  ↓ (user_id in session)
/dashboard
  ↓ (shows user profile)
Ready to use! ✓
```

---

## Your Implementation Includes

✅ PKCE OAuth (most secure method)
✅ Automatic token refresh
✅ SQLite database storage
✅ Flask session management
✅ Spotify user profile fetching
✅ Error handling

---

## Current Configuration

```
Local URL:          http://127.0.0.1:5000
Redirect URI:       http://127.0.0.1:5000/callback
Database:           sqlite:///spotify_emotion.db
Login Route:        GET /login
Callback Route:     GET /callback
Dashboard:          GET /dashboard
```

---

## Database Schema

User table stores:
- `spotify_id` - Your unique Spotify ID
- `access_token` - For API calls (expires in 1 hour)
- `refresh_token` - For renewing tokens
- `token_expires_at` - When token expires
- `display_name` - Your Spotify name

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Not Found" at /callback | Check SPOTIFY_REDIRECT_URI in .env |
| "Missing verifier" | Visit /login first to start OAuth flow |
| "Token exchange failed" | Auth code expired, try again |
| Token not saving | Check database file exists |

---

## Test Your Setup

```bash
python verify_setup.py
```

Expected output:
```
✓ SPOTIFY_CLIENT_ID: 3dc12a8b6bdb44b9bf576224b8c42e1d
✓ SPOTIFY_REDIRECT_URI: http://127.0.0.1:5000/callback
✓ DATABASE_URL: sqlite:///spotify_emotion.db
✓ FLASK_SECRET_KEY: SET
✓ Total routes registered: 17
✓ Callback routes: 3
```

---

## Useful Commands

```bash
# Run Flask server
python app.py

# Run setup verification
python verify_setup.py

# Run OAuth flow test
python test_full_flow.py

# View all routes
python -c "from app import create_app; app = create_app(); [print(r.rule) for r in app.url_map.iter_rules()]"
```

---

## Token Refresh (Automatic)

Your app automatically refreshes tokens when:
- Token expires (1 hour)
- You make an API call
- Token within 60 seconds of expiry

Use helper function:
```python
from routes.auth import _ensure_token
from models import User

user = User.query.get(user_id)
valid_token = _ensure_token(user)
# Always returns a valid access token
```

---

## Files You Need

✅ `.env` - Environment variables (configured)
✅ `routes/auth.py` - OAuth logic (complete)
✅ `models.py` - User model (complete)
✅ `config.py` - Configuration (complete)
✅ `app.py` - Flask factory (complete)

---

## Next: Use the Token

Once you have the token, use it to call Spotify API:

```python
import requests
from routes.auth import _ensure_token

user = User.query.get(session['user_id'])
token = _ensure_token(user)

# Call any Spotify API endpoint
headers = {"Authorization": f"Bearer {token}"}
response = requests.get(
    "https://api.spotify.com/v1/me/player",
    headers=headers
)
```

---

## Production Deployment

When deploying:
1. Update SPOTIFY_REDIRECT_URI to your domain
2. Update FLASK_SECRET_KEY to a strong random string
3. Use PostgreSQL instead of SQLite
4. Set FLASK_ENV=production
5. Use Gunicorn or similar production server

---

## Support

- Spotify API Docs: https://developer.spotify.com/documentation/
- OAuth Flow: https://developer.spotify.com/documentation/general/guides/authorization/
- Flask Docs: https://flask.palletsprojects.com/

---

✓ **YOUR APP IS READY FOR LOCAL TESTING!**

Run `python app.py` and visit `http://127.0.0.1:5000/login` 🎉
