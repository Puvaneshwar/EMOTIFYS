from flask import Blueprint, request, jsonify
from bs4 import BeautifulSoup
import requests

lyrics_bp = Blueprint('lyrics', __name__)

GENIUS_TOKEN = "8XD9U5Sb8IIq77ZdrKFgA_Mv_54zvDpbb1tg0Eg-tMtEaFqBeznk4eMgcJGXVAua"

@lyrics_bp.route('/get_lyrics')
def get_lyrics():
    artist = request.args.get('artist')
    title = request.args.get('title')

    if not artist or not title:
        return jsonify({'error': 'Missing artist or title'}), 400

    try:
        # Search for the song on Genius
        search_url = f"https://api.genius.com/search?q={artist} {title}"
        headers = {"Authorization": f"Bearer {GENIUS_TOKEN}"}
        search_response = requests.get(search_url, headers=headers).json()

        if not search_response.get('response', {}).get('hits'):
            return jsonify({'lyrics': 'No lyrics found for this track.'})

        # Get the first result's URL
        song_url = search_response['response']['hits'][0]['result']['url']
        
        # Scrape the lyrics from the song page
        page = requests.get(song_url)
        soup = BeautifulSoup(page.text, 'html.parser')
        
        # Try different selectors that Genius might be using
        lyrics_div = (soup.find('div', class_='lyrics') or 
                     soup.find('div', class_='Lyrics__Container-sc-1ynbvzw-6') or
                     soup.find('div', {'data-lyrics-container': 'true'}))
        
        if lyrics_div:
            # Clean up the lyrics text
            lyrics = lyrics_div.get_text(separator='\n').strip()
            return jsonify({'lyrics': lyrics})
        else:
            return jsonify({'lyrics': 'Could not extract lyrics from the page.'})
            
    except Exception as e:
        print(f"Error fetching lyrics: {str(e)}")
        return jsonify({'lyrics': 'Error fetching lyrics. Please try again later.'}), 500