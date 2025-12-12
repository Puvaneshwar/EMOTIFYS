import os
import base64
import hashlib
import secrets
import time
import requests
from urllib.parse import urlencode
from flask import Blueprint, current_app, session, redirect, request, url_for, jsonify
from app import db
from models import User
from functools import wraps
from flask import Response

auth_bp = Blueprint("auth", __name__)

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def _check_tunnel_auth():
    user = current_app.config.get("TUNNEL_USER") or ""
    pw = current_app.config.get("TUNNEL_PASS") or ""
    # If not configured, do not enforce auth
    if not user or not pw:
        return True
    # Check header token first
    token = request.headers.get("X-TUNNEL-TOKEN")
    if token and token == pw:
        return True
    # Check basic auth
    auth = request.authorization
    if auth and auth.username == user and auth.password == pw:
        return True
    return False


def require_tunnel_auth(f):
    @wraps(f)
    def wrapped(*args, **kwargs):
        if _check_tunnel_auth():
            return f(*args, **kwargs)
        return Response('Authentication required', 401, {'WWW-Authenticate': 'Basic realm="Login Required"'})
    return wrapped

def create_code_verifier(length: int = 64) -> str:
    charset = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"
    return "".join(secrets.choice(charset) for _ in range(length))

def code_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode()).digest()
    return b64url(digest)

@auth_bp.route("/login")
def login():
    client_id = current_app.config["SPOTIFY_CLIENT_ID"]
    redirect_uri = current_app.config["SPOTIFY_REDIRECT_URI"]
    if not client_id:
        return "Missing SPOTIFY_CLIENT_ID env var", 500

    verifier = create_code_verifier()
    session["code_verifier"] = verifier
    challenge = code_challenge(verifier)
    scope = " ".join([
        "user-read-email",
        "user-read-private",
        "user-read-playback-state",
        "user-modify-playback-state",
        "streaming",
    ])
    params = {
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": redirect_uri,
        "code_challenge_method": "S256",
        "code_challenge": challenge,
        "scope": scope,
        "state": secrets.token_urlsafe(16),
    }
    return redirect(f"https://accounts.spotify.com/authorize?{urlencode(params)}")

@auth_bp.route("/callback", methods=["GET"])
def callback_get():
    """Alias route for /auth/spotify-callback compatibility."""
    code = request.args.get("code")
    if not code:
        return redirect(url_for("home"))
    return _exchange_code_and_store(code)

@auth_bp.route("/auth/spotify-callback", methods=["GET"]) 
def spotify_callback_get():
    """Spotify OAuth callback - no tunnel auth needed for GET (external redirect)."""
    code = request.args.get("code")
    if not code:
        return redirect(url_for("home"))
    return _exchange_code_and_store(code)

@auth_bp.route("/auth/spotify-callback", methods=["POST"]) 
@require_tunnel_auth
def spotify_callback_post():
    payload = request.get_json(force=True, silent=True) or {}
    code = payload.get("code")
    verifier = payload.get("code_verifier") or session.get("code_verifier")
    if not code:
        return jsonify({"error": "missing_code"}), 400
    return _exchange_code_and_store(code, verifier_override=verifier)

def _exchange_code_and_store(code: str, verifier_override: str | None = None):
    client_id = current_app.config["SPOTIFY_CLIENT_ID"]
    redirect_uri = current_app.config["SPOTIFY_REDIRECT_URI"]
    verifier = verifier_override or session.get("code_verifier")
    if not verifier:
        return "Missing verifier", 400
    data = {
        "client_id": client_id,
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
        "code_verifier": verifier,
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    # If a client secret is configured, send it as a Basic auth header. This
    # supports confidential Spotify apps that require client credentials for
    # the token exchange. For PKCE public clients, the secret may be omitted.
    client_secret = current_app.config.get("SPOTIFY_CLIENT_SECRET") or ""
    if client_secret:
        creds = f"{client_id}:{client_secret}".encode()
        headers["Authorization"] = f"Basic {base64.b64encode(creds).decode()}"
    res = requests.post("https://accounts.spotify.com/api/token", data=data, headers=headers)
    if res.status_code != 200:
        return f"Token exchange failed: {res.text}", 400
    token_data = res.json()
    access_token = token_data.get("access_token")
    refresh_token = token_data.get("refresh_token")
    expires_in = token_data.get("expires_in", 3600)
    session.pop("code_verifier", None)

    me = requests.get("https://api.spotify.com/v1/me", headers={"Authorization": f"Bearer {access_token}"})
    if me.status_code != 200:
        return f"Failed to fetch profile: {me.text}", 400
    profile = me.json()
    spotify_id = profile.get("id")
    display_name = profile.get("display_name") or profile.get("id")

    user = User.query.filter_by(spotify_id=spotify_id).first()
    if not user:
        user = User(spotify_id=spotify_id, display_name=display_name)
        db.session.add(user)
    user.access_token = access_token
    user.refresh_token = refresh_token
    user.token_expires_at = int(time.time()) + int(expires_in)
    db.session.commit()

    session["user_id"] = user.id
    return redirect(url_for("dashboard"))

def _ensure_token(user: User) -> str | None:
    if not user or not user.access_token:
        return None
    now = int(time.time())
    if user.token_expires_at and now < user.token_expires_at - 60:
        return user.access_token
    if not user.refresh_token:
        return user.access_token
    data = {
        "client_id": current_app.config["SPOTIFY_CLIENT_ID"],
        "grant_type": "refresh_token",
        "refresh_token": user.refresh_token,
    }
    # Include client secret as Basic auth when present (confidential clients).
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    client_secret = current_app.config.get("SPOTIFY_CLIENT_SECRET") or ""
    if client_secret:
        creds = f"{current_app.config['SPOTIFY_CLIENT_ID']}:{client_secret}".encode()
        headers["Authorization"] = f"Basic {base64.b64encode(creds).decode()}"
    res = requests.post("https://accounts.spotify.com/api/token", data=data, headers=headers)
    if res.status_code != 200:
        return user.access_token
    td = res.json()
    user.access_token = td.get("access_token", user.access_token)
    expires_in = td.get("expires_in", 3600)
    user.token_expires_at = int(time.time()) + int(expires_in)
    db.session.commit()
    return user.access_token

