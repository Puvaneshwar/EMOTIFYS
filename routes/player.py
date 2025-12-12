import requests
from flask import Blueprint, session, jsonify, request
from models import User
from .auth import _ensure_token

player_bp = Blueprint("player", __name__)

@player_bp.route("/play/<playlist_id>", methods=["GET", "PUT"])
def play_playlist(playlist_id):
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    context_uri = f"spotify:playlist:{playlist_id}"
    device_id = request.args.get("device_id")
    url = "https://api.spotify.com/v1/me/player/play"
    if device_id:
        url += f"?device_id={device_id}"
    res = requests.put(url, json={"context_uri": context_uri}, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    if res.status_code not in (200, 202, 204):
        # try to activate a device then retry
        dev = requests.get("https://api.spotify.com/v1/me/player/devices", headers={"Authorization": f"Bearer {token}"})
        if dev.status_code == 200:
            devices = dev.json().get("devices", [])
            target = None
            for d in devices:
                if d.get("is_active"):
                    target = d
                    break
            if not target and devices:
                target = devices[0]
            if target:
                requests.put("https://api.spotify.com/v1/me/player", json={"device_ids": [target.get("id")], "play": False}, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
                res = requests.put("https://api.spotify.com/v1/me/player/play", json={"context_uri": context_uri}, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        if res.status_code not in (200, 202, 204):
            return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify({"status": "playing", "playlist_id": playlist_id}), 200


@player_bp.route("/player/play-track", methods=["PUT"])
def play_track():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400

    payload = request.get_json(silent=True) or {}
    track_uri = (payload.get("track_uri") or "").strip()
    if not track_uri:
        return jsonify({"error": "missing_track_uri"}), 400

    device_id = request.args.get("device_id")
    url = "https://api.spotify.com/v1/me/player/play"
    if device_id:
        url += f"?device_id={device_id}"

    res = requests.put(
        url,
        json={"uris": [track_uri]},
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    if res.status_code not in (200, 202, 204):
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400

    return jsonify({"status": "playing", "track_uri": track_uri}), 200

@player_bp.route("/player/pause")
def pause():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    res = requests.put("https://api.spotify.com/v1/me/player/pause", headers={"Authorization": f"Bearer {token}"})
    if res.status_code not in (200, 202, 204):
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify({"status": "paused"}), 200

@player_bp.route("/player/resume")
def resume():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    res = requests.put("https://api.spotify.com/v1/me/player/play", headers={"Authorization": f"Bearer {token}"})
    if res.status_code not in (200, 202, 204):
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify({"status": "resumed"}), 200

@player_bp.route("/player/now-playing")
def now_playing():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    # Query Spotify for the currently playing track
    res = requests.get("https://api.spotify.com/v1/me/player/currently-playing", headers={"Authorization": f"Bearer {token}"})
    if res.status_code == 204:
        return jsonify({"playing": False, "message": "No track playing"}), 200
    if res.status_code == 200:
        # Return the Spotify payload in a shape the frontend expects (item + playback flags)
        data = res.json()
        item = data.get("item") or {}
        return jsonify({
            "item": item,
            "is_playing": data.get("is_playing", False),
            "progress_ms": data.get("progress_ms"),
            "duration_ms": (item.get("duration_ms") if item else None),
            "shuffle_state": data.get("shuffle_state"),
            "repeat_state": data.get("repeat_state"),
        }), 200
    if res.status_code == 401:
        return jsonify({"error": "unauthorized_spotify", "detail": res.text}), 401
    return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400

@player_bp.route("/player/next")
def next_track():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    res = requests.post("https://api.spotify.com/v1/me/player/next", headers={"Authorization": f"Bearer {token}"})
    if res.status_code not in (200, 202, 204):
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify({"status": "skipped"}), 200


@player_bp.route("/player/previous", methods=["POST"])
def previous_track():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    res = requests.post("https://api.spotify.com/v1/me/player/previous", headers={"Authorization": f"Bearer {token}"})
    if res.status_code not in (200, 202, 204):
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify({"status": "reversed"}), 200


@player_bp.route("/player/shuffle")
def shuffle():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    state_res = requests.get("https://api.spotify.com/v1/me/player", headers={"Authorization": f"Bearer {token}"})
    if state_res.status_code != 200:
        return jsonify({"error": "spotify_error", "status": state_res.status_code, "detail": state_res.text}), 400
    current_state = (state_res.json() or {}).get("shuffle_state", False)
    new_state = not current_state
    res = requests.put(
        "https://api.spotify.com/v1/me/player/shuffle",
        params={"state": str(new_state).lower()},
        headers={"Authorization": f"Bearer {token}"},
    )
    if res.status_code not in (200, 202, 204):
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify({"shuffle_state": new_state}), 200


@player_bp.route("/player/repeat")
def repeat():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    state_res = requests.get("https://api.spotify.com/v1/me/player", headers={"Authorization": f"Bearer {token}"})
    if state_res.status_code != 200:
        return jsonify({"error": "spotify_error", "status": state_res.status_code, "detail": state_res.text}), 400
    current_state = (state_res.json() or {}).get("repeat_state", "off") or "off"
    modes = ["off", "context", "track"]
    try:
        idx = modes.index(current_state)
    except ValueError:
        idx = 0
    new_state = modes[(idx + 1) % len(modes)]
    res = requests.put(
        "https://api.spotify.com/v1/me/player/repeat",
        params={"state": new_state},
        headers={"Authorization": f"Bearer {token}"},
    )
    if res.status_code not in (200, 202, 204):
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify({"repeat_state": new_state}), 200


@player_bp.route("/player/volume", methods=["PUT"])
def set_volume():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    try:
        value = int(request.args.get("value", 50))
    except ValueError:
        value = 50
    value = max(0, min(100, value))
    res = requests.put(
        "https://api.spotify.com/v1/me/player/volume",
        params={"volume_percent": value},
        headers={"Authorization": f"Bearer {token}"},
    )
    if res.status_code not in (200, 202, 204):
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify({"volume_percent": value}), 200

@player_bp.route("/player/devices")
def devices():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    res = requests.get("https://api.spotify.com/v1/me/player/devices", headers={"Authorization": f"Bearer {token}"})
    if res.status_code != 200:
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify(res.json()), 200

@player_bp.route("/player/web-token")
def web_token():
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    return jsonify({"access_token": token}), 200

@player_bp.route("/player/activate/<device_id>", methods=["POST"]) 
def activate_device(device_id):
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    token = _ensure_token(user)
    if not token:
        return jsonify({"error": "no_token"}), 400
    res = requests.put(
        "https://api.spotify.com/v1/me/player",
        json={"device_ids": [device_id], "play": False},
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    )
    if res.status_code not in (200, 202, 204):
        return jsonify({"error": "spotify_error", "status": res.status_code, "detail": res.text}), 400
    return jsonify({"status": "activated", "device_id": device_id}), 200
