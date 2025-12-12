import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-secret")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///database.sqlite")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SPOTIFY_CLIENT_ID = os.environ.get("SPOTIFY_CLIENT_ID", "")
    # Default to the HTTPS loca.lt tunnel address present in .env so the app
    # uses an HTTPS redirect if no environment override is provided.
    SPOTIFY_REDIRECT_URI = os.environ.get(
        "SPOTIFY_REDIRECT_URI",
        "https://bumpy-fans-end.loca.lt/auth/spotify-callback",
    )
    # Optional tunnel protection credentials. If both are set, the app will
    # require either HTTP Basic Auth (username/password) or an X-TUNNEL-TOKEN
    # header matching the password for the Spotify callback endpoints.
    TUNNEL_USER = os.environ.get("TUNNEL_USER", "")
    TUNNEL_PASS = os.environ.get("TUNNEL_PASS", "")

