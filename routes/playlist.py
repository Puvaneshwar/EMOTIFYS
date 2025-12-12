# routes/playlist.py
from flask import Blueprint, render_template, current_app, session, request

import requests
from models import Playlist, User
from .auth import _ensure_token

playlist_bp = Blueprint("playlist", __name__)

# Mood metadata
MOOD_METADATA = {
    'happy': {
        'title': 'Happy Vibes',
        'description': 'Songs to match your happy mood',
        'default_cover': '/static/images/happy-cover.jpg'
    },
    'sad': {
        'title': 'Moody Melodies',
        'description': 'Songs to sit with your feelings',
        'default_cover': '/static/images/sad-cover.jpg'
    },
    'angry': {
        'title': 'Beast Mode',
        'description': 'Channel your energy with these powerful tracks',
        'default_cover': '/static/images/angry-cover.jpg'
    },
    'neutral': {
        'title': 'Chill Vibes',
        'description': 'Relaxing tunes to keep you grounded',
        'default_cover': '/static/images/neutral-cover.jpg'
    }
}

def _populate_spotify_playlist_context(context, playlist_id, token):
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"https://api.spotify.com/v1/playlists/{playlist_id}",
            headers=headers,
            timeout=5,
        )
        if response.status_code == 200:
            playlist_data = response.json()
            images = playlist_data.get("images") or []
            cover_url = None
            for img in images:
                url = img.get("url")
                if url:
                    cover_url = url
                    break
            if not cover_url:
                cover_url = context.get("playlist_cover_url") or "/static/images/default-cover.jpg"
            context.update(
                {
                    "playlist_title": playlist_data.get("name")
                    or context.get("playlist_title")
                    or "Playlist",
                    "playlist_description": playlist_data.get("description")
                    or context.get("playlist_description")
                    or "",
                    "playlist_cover_url": cover_url,
                }
            )
            items = (playlist_data.get("tracks") or {}).get("items") or []
            tracks = []
            for item in items:
                track = item.get("track") or {}
                if not track:
                    continue
                album = track.get("album") or {}
                images = album.get("images") or []
                album_cover = images[0].get("url") if images else None
                artists = track.get("artists") or []
                tracks.append(
                    {
                        "name": track.get("name"),
                        "artists": ", ".join(
                            a.get("name") for a in artists if a.get("name")
                        ),
                        "album": album.get("name"),
                        "duration_ms": track.get("duration_ms"),
                        "preview_url": track.get("preview_url"),
                        "external_url": (track.get("external_urls") or {}).get(
                            "spotify"
                        ),
                        "track_uri": track.get("uri"),
                        "track_id": track.get("id"),
                        "album_cover_url": album_cover,
                    }
                )
            context["tracks"] = tracks
        elif response.status_code == 401:
            context["auth_error"] = "unauthorized_spotify"
        else:
            current_app.logger.warning(
                "Spotify playlist fetch failed: %s %s",
                response.status_code,
                response.text,
            )
    except Exception as e:
        current_app.logger.error("Error fetching playlist from Spotify: %s", str(e))


@playlist_bp.route("/<mood_or_id>")
def playlist(mood_or_id):
    identifier = (mood_or_id or "").strip()
    mood_key = identifier.lower()
    context = {
        "is_mood": False,
        "playlist_title": "Playlist",
        "playlist_description": "",
        "playlist_cover_url": "/static/images/default-cover.jpg",
        "playlist_id": identifier,
        "tracks": [],
        "mood": None,
        "auth_error": None,
        "requires_login": False,
        "autoplay": False,
    }

    user = None
    token = None
    user_id = session.get("user_id")
    if user_id:
        user = User.query.get(user_id)
        if user:
            token = _ensure_token(user)
            if not token:
                context["auth_error"] = "no_token"
    else:
        context["requires_login"] = True

    if mood_key in MOOD_METADATA:
        mood_data = MOOD_METADATA[mood_key]
        context.update(
            {
                "is_mood": True,
                "mood": mood_key,
                "playlist_title": mood_data["title"],
                "playlist_description": mood_data["description"],
                "playlist_cover_url": mood_data["default_cover"],
            }
        )
        playlist = Playlist.query.filter_by(emotion=mood_key).first()
        if playlist:
            spotify_playlist_id = playlist.playlist_uri.split(":")[-1]
            context["playlist_id"] = spotify_playlist_id
            if token:
                _populate_spotify_playlist_context(context, spotify_playlist_id, token)
    else:
        context["playlist_id"] = identifier
        if token:
            _populate_spotify_playlist_context(context, identifier, token)

    auto_param = (request.args.get("auto") or "").lower()
    if (
        auto_param in ("1", "true", "yes")
        and context.get("playlist_id")
        and not context.get("requires_login")
        and not context.get("auth_error")
    ):
        context["autoplay"] = True

    return render_template("playlist.html", **context)