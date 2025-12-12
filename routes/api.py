from flask import Blueprint, request, jsonify, session, current_app
from app import db
from models import Mood, Playlist, User
import requests
from .auth import _ensure_token

api_bp = Blueprint("api", __name__)

@api_bp.route("/emotion-detected", methods=["POST"])
def emotion_detected():
    payload = request.get_json(force=True, silent=True) or {}
    emotion = (payload.get("emotion") or "").strip().lower()
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    user = User.query.get(uid)
    if not emotion:
        return jsonify({"error": "missing_emotion"}), 400
    mood = Mood(user_id=user.id, emotion=emotion)
    db.session.add(mood)
    playlist = Playlist.query.filter_by(emotion=emotion).first()
    db.session.commit()
    if not playlist:
        return jsonify({"emotion": emotion, "playlist": None}), 200
    pid = playlist.playlist_uri.split(":")[-1]
    return jsonify({
        "emotion": emotion,
        "playlist": {
            "id": pid,
            "uri": playlist.playlist_uri,
            "name": playlist.playlist_name,
        }
    }), 200

@api_bp.route("/playlists", methods=["GET"])
def list_playlists():
    items = Playlist.query.all()
    data = []
    # Try to fetch playlist images using the signed-in user's token when available
    uid = session.get("user_id")
    token = None
    if uid:
        user = User.query.get(uid)
        token = _ensure_token(user)

    for p in items:
        pid = p.playlist_uri.split(":")[-1]
        cover_url = None
        if token:
            try:
                resp = requests.get(f"https://api.spotify.com/v1/playlists/{pid}", headers={"Authorization": f"Bearer {token}"}, timeout=5)
                if resp.status_code == 200:
                    pl = resp.json()
                    images = (pl.get("images") or [])
                    if images:
                        # choose largest available image
                        cover = sorted(images, key=lambda x: x.get("width", 0), reverse=True)[0]
                        cover_url = cover.get("url")
            except Exception:
                # don't fail the whole request if Spotify call fails
                cover_url = None

        data.append({
            "id": p.id,
            "emotion": p.emotion,
            "name": p.playlist_name,
            "uri": p.playlist_uri,
            "playlist_id": pid,
            "cover_url": cover_url,
        })
    return jsonify({"playlists": data}), 200

@api_bp.route("/chat", methods=["POST"])
def chat():
    """
    Chatbot endpoint that processes user messages and returns friendly responses.
    Optionally uses emotion context to personalize responses.
    """
    payload = request.get_json(force=True, silent=True) or {}
    user_message = (payload.get("message") or "").strip()
    emotion = (payload.get("emotion") or "").strip().lower()
    playlist_info = payload.get("playlist_info") or {}
    chat_history = payload.get("chat_history") or []
    
    uid = session.get("user_id")
    if not uid:
        return jsonify({"error": "unauthorized"}), 401
    
    if not user_message:
        return jsonify({"error": "missing_message"}), 400
    
    # Generate a friendly, context-aware response
    response = generate_chatbot_response(user_message, emotion, playlist_info, chat_history)
    
    return jsonify({"response": response}), 200


def generate_chatbot_response(user_message, emotion, playlist_info, chat_history):
    """
    Generate a friendly, empathetic chatbot response.
    Optionally personalizes based on detected emotion.
    """
    message_lower = user_message.lower()
    
    # Define response templates based on keywords and emotion context
    emotion_emoji_map = {
        'happy': '😊',
        'sad': '😢',
        'angry': '😠',
        'neutral': '😐',
        'fear': '😨',
        'disgust': '🤢',
        'surprise': '😲'
    }
    
    # Greeting responses
    if any(word in message_lower for word in ['hi', 'hey', 'hello', 'greetings']):
        if emotion:
            emotion_emoji = emotion_emoji_map.get(emotion, '😊')
            return f"{emotion_emoji} Hey there! I see you're feeling {emotion}. Want me to help you find the perfect music for that mood, or do you want to chat?"
        return "👋 Hey! I'm Mood Buddy. How can I help you today?"
    
    # Emotion-related questions
    if any(word in message_lower for word in ['feel', 'mood', 'emotion', 'feeling']):
        if emotion:
            emotion_emoji = emotion_emoji_map.get(emotion, '😊')
            return f"{emotion_emoji} I can see you're feeling {emotion} right now. That's totally valid! Would you like me to play some music to match your mood, or would you prefer something uplifting instead?"
        return "🤔 Sounds like something's on your mind. Try detecting your emotion with the camera, and I'll help you find music that matches your vibe!"
    
    # Music/Playlist requests
    if any(word in message_lower for word in ['music', 'play', 'song', 'playlist', 'track']):
        if emotion and playlist_info.get('playlist_name'):
            return f"🎵 Great! I've got the perfect {emotion} playlist for you: '{playlist_info['playlist_name']}'. Hit play and enjoy!"
        elif emotion:
            return f"🎵 Let me find a {emotion} playlist for you. Try detecting your emotion first, then I can suggest the perfect music!"
        return "🎵 I'd love to help you find music! First, let me detect your emotion, then I'll suggest the perfect playlist."
    
    # Help/Guide requests
    if any(word in message_lower for word in ['help', 'guide', 'how', 'what', 'instructions']):
        return "📖 Here's what I can do:\n• Detect your emotion with your webcam\n• Suggest playlists based on your mood\n• Help you explore different emotions\n• Chat about how you're feeling\n\nTry uploading an image or starting a webcam session to get started!"
    
    # Action suggestions
    if any(word in message_lower for word in ['suggest', 'what should', 'recommend', 'advice']):
        actions = [
            "🎥 Why not detect your emotion with the webcam?",
            "📸 Upload an image for emotion detection.",
            "🎵 Play one of the mood playlists.",
            "🔄 Try detecting again to see if your mood has changed."
        ]
        import random
        return random.choice(actions) + " What sounds good to you?"
    
    # Gratitude responses
    if any(word in message_lower for word in ['thanks', 'thank you', 'appreciate', 'grateful']):
        return "🙏 You're welcome! I'm here whenever you need me. Enjoy the music!"
    
    # Positive affirmations
    if any(word in message_lower for word in ['good', 'great', 'awesome', 'love', 'happy']):
        return "😊 I'm so glad you're in a good place! Keep riding that positive energy. Want some uplifting music to go with it?"
    
    # Sad/Down responses
    if any(word in message_lower for word in ['sad', 'down', 'bad', 'terrible', 'awful', 'upset']):
        return "💙 I hear you. Sometimes we all have tough days. Let me help brighten your mood—want me to suggest some uplifting music or would you rather explore your feelings first?"
    
    # Default friendly response with engagement
    default_responses = [
        "That's interesting! 🤔 Tell me more about how you're feeling right now.",
        "I hear you! 👂 Would you like to detect your emotion so I can suggest something perfect for your mood?",
        "Got it! 💭 Is there anything music-related I can help you with today?",
        "Nice! 😊 Want me to detect your emotion and find the perfect playlist for you?"
    ]
    import random
    return random.choice(default_responses)

