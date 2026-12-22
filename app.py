import os
from flask import Flask, render_template, redirect, url_for, session
from datetime import timedelta
from flask_cors import CORS



from extensions import db

def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object("config.Config")
    app.permanent_session_lifetime = timedelta(days=7)
    
    # Enable CORS for all routes
    CORS(app)

    db.init_app(app)
    with app.app_context():
        from models import User, Mood, Playlist
        db.create_all()
        seed_playlists()

    from routes.auth import auth_bp
    from routes.api import api_bp
    from routes.player import player_bp
    from routes.playlist import playlist_bp
    from routes.lyrics import lyrics_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(player_bp)
    app.register_blueprint(playlist_bp, url_prefix="/playlist")
    app.register_blueprint(lyrics_bp, url_prefix='/lyrics')


    @app.route("/")
    def home():
        if session.get("user_id"):
            return redirect(url_for("dashboard"))
        return render_template("home.html")

    @app.route("/dashboard")
    def dashboard():
        user = None
        uid = session.get("user_id")
        if uid:
            from models import User
            user = User.query.get(uid)
        return render_template("dashboard.html", user=user)

    @app.route("/docs")
    def docs():
        return render_template("documentation.html", hide_player=True, hide_chatbot=True)

    return app

def seed_playlists():
    from models import Playlist
    presets = [
        ("happy", "spotify:playlist:7zJa8JGysjiAbb39IvXWHU", "Happy songs"),
        ("sad", "spotify:playlist:0eHt8qiuD94NBYFshD5Oni", "Sad Songs"),
        ("angry", "spotify:playlist:0IeZiVQVC2eW8GMXeP8xYj", "Beast Mode"),
        ("neutral", "spotify:playlist:4X6wzlOxn5udkmaWzMOhID", "LoFi Beats"),
    ]
    for emotion, uri, name in presets:
        if not Playlist.query.filter_by(emotion=emotion).first():
            p = Playlist(emotion=emotion, playlist_uri=uri, playlist_name=name)
            db.session.add(p)
    db.session.commit()

if __name__ == "__main__":
    app = create_app()
    # IMPORTANT: allow external network access for Cloudflare Tunnel
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=True)
