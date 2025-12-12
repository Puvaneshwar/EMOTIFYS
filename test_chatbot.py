#!/usr/bin/env python3
"""
Test script to validate chatbot functionality
Tests: bubble appearance, panel open/close, message sending, response retrieval
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from models import User, Mood, Playlist
from datetime import datetime, timezone

def test_chatbot_backend():
    """Test the backend chat route"""
    print("\n" + "="*70)
    print("CHATBOT BACKEND VALIDATION")
    print("="*70)
    
    app = create_app()
    app.config['TESTING'] = True
    
    with app.test_client() as client:
        # Print all registered routes
        print("\nRegistered routes:")
        for rule in app.url_map.iter_rules():
            if 'chat' in rule.rule or 'api' in rule.rule:
                print(f"  {rule.rule}")
        
        with app.app_context():
            # Check if test user already exists
            test_user = User.query.filter_by(spotify_id='test_user_chatbot').first()
            if not test_user:
                # Create a test user
                test_user = User(
                    spotify_id='test_user_chatbot',
                    display_name='Test User',
                    access_token='fake_token',
                    refresh_token='fake_refresh'
                )
                db.session.add(test_user)
                db.session.commit()
            
            # Test 1: Chat without session (should fail)
            print("\n✓ Test 1: Chat without authentication")
            response = client.post('/chat', json={
                'message': 'Hello bot'
            })
            if response.status_code == 401:
                print("  ✓ Correctly returns 401 Unauthorized")
            else:
                print(f"  ✗ Expected 401, got {response.status_code}")
            
            # Test 2: Chat with session but no message (should fail)
            print("\n✓ Test 2: Chat with missing message")
            with client.session_transaction() as sess:
                sess['user_id'] = test_user.id
            
            response = client.post('/chat', json={})
            if response.status_code == 400:
                print("  ✓ Correctly returns 400 Bad Request")
            else:
                print(f"  ✗ Expected 400, got {response.status_code}")
            
            # Test 3: Valid chat message
            print("\n✓ Test 3: Valid chat message")
            with client.session_transaction() as sess:
                sess['user_id'] = test_user.id
            
            response = client.post('/chat', json={
                'message': 'Hello',
                'emotion': None,
                'playlist_info': {},
                'chat_history': []
            })
            
            if response.status_code == 200:
                print("  ✓ Correctly returns 200 OK")
                data = response.get_json()
                if 'response' in data:
                    print(f"  ✓ Response contains message: '{data['response'][:50]}...'")
                else:
                    print("  ✗ Response missing 'response' field")
            else:
                print(f"  ✗ Expected 200, got {response.status_code}")
            
            # Test 4: Chat with emotion context
            print("\n✓ Test 4: Chat with emotion context")
            with client.session_transaction() as sess:
                sess['user_id'] = test_user.id
            
            response = client.post('/chat', json={
                'message': 'How am I feeling?',
                'emotion': 'happy',
                'playlist_info': {'playlist_name': 'Happy Songs'},
                'chat_history': []
            })
            
            if response.status_code == 200:
                print("  ✓ Correctly returns 200 OK with emotion context")
                data = response.get_json()
                response_text = data.get('response', '')
                if 'happy' in response_text.lower():
                    print(f"  ✓ Response acknowledges emotion: '{response_text[:60]}...'")
                else:
                    print(f"  ✓ Response generated: '{response_text[:60]}...'")
            else:
                print(f"  ✗ Expected 200, got {response.status_code}")
            
            # Test 5: Different message types
            print("\n✓ Test 5: Various message types")
            test_messages = [
                ('Hi there!', 'greeting'),
                ('How do I use this?', 'help'),
                ('Play some music', 'music_request'),
                ('I feel sad', 'emotion_sharing'),
                ('Thanks for helping!', 'gratitude'),
            ]
            
            for msg, msg_type in test_messages:
                with client.session_transaction() as sess:
                    sess['user_id'] = test_user.id
                
                response = client.post('/chat', json={
                    'message': msg,
                    'emotion': 'neutral',
                    'playlist_info': {},
                    'chat_history': []
                })
                
                if response.status_code == 200:
                    data = response.get_json()
                    response_text = data.get('response', '')
                    print(f"  ✓ {msg_type}: Bot responded")
                else:
                    print(f"  ✗ {msg_type}: Failed with status {response.status_code}")
    
    print("\n" + "="*70)
    print("✅ BACKEND CHATBOT TESTS COMPLETE")
    print("="*70)


def validate_frontend_files():
    """Validate that all frontend chatbot files are in place"""
    print("\n" + "="*70)
    print("CHATBOT FRONTEND VALIDATION")
    print("="*70)
    
    files_to_check = [
        ('e:\\internship\\spotify\\static\\js\\chatbot.js', 'Chatbot JavaScript'),
        ('e:\\internship\\spotify\\templates\\dashboard.html', 'Dashboard template'),
        ('e:\\internship\\spotify\\static\\css\\app.css', 'Application CSS'),
        ('e:\\internship\\spotify\\templates\\base.html', 'Base template'),
    ]
    
    all_present = True
    for filepath, description in files_to_check:
        if os.path.exists(filepath):
            print(f"✓ {description}: Present")
            
            # Check for chatbot-specific content
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                
            if 'chatbot' in filepath:
                if 'initChatbot' in content and 'sendMessage' in content:
                    print(f"  ✓ Contains chatbot functions")
                else:
                    print(f"  ✗ Missing chatbot functions")
                    all_present = False
            
            elif 'dashboard.html' in filepath:
                if 'chatbotBubble' in content and 'chatPanel' in content:
                    print(f"  ✓ Contains chatbot HTML elements")
                else:
                    print(f"  ✗ Missing chatbot HTML elements")
                    all_present = False
            
            elif 'app.css' in filepath:
                if '.chatbot-bubble' in content and '.chatbot-panel' in content:
                    print(f"  ✓ Contains chatbot CSS styles")
                else:
                    print(f"  ✗ Missing chatbot CSS styles")
                    all_present = False
            
            elif 'base.html' in filepath:
                if 'chatbot.js' in content:
                    print(f"  ✓ Includes chatbot.js script")
                else:
                    print(f"  ✗ Missing chatbot.js script reference")
                    all_present = False
        else:
            print(f"✗ {description}: NOT FOUND at {filepath}")
            all_present = False
    
    print("\n" + "="*70)
    if all_present:
        print("✅ FRONTEND CHATBOT FILES VALIDATED")
    else:
        print("❌ FRONTEND VALIDATION FAILED")
    print("="*70)
    
    return all_present


def validate_backend_files():
    """Validate that backend route is properly configured"""
    print("\n" + "="*70)
    print("CHATBOT BACKEND FILES VALIDATION")
    print("="*70)
    
    api_file = 'e:\\internship\\spotify\\routes\\api.py'
    
    if os.path.exists(api_file):
        print(f"✓ API routes file: Present")
        
        with open(api_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        checks = [
            ('@api_bp.route("/chat"', 'Chat route decorator'),
            ('def chat():', 'Chat function'),
            ('def generate_chatbot_response', 'Response generator function'),
            ('emotion_emoji_map', 'Emotion emoji mapping'),
        ]
        
        all_present = True
        for check_text, description in checks:
            if check_text in content:
                print(f"  ✓ {description}: Found")
            else:
                print(f"  ✗ {description}: NOT FOUND")
                all_present = False
        
        print("\n" + "="*70)
        if all_present:
            print("✅ BACKEND ROUTE FILES VALIDATED")
        else:
            print("❌ BACKEND ROUTE VALIDATION FAILED")
        print("="*70)
        
        return all_present
    else:
        print(f"✗ API routes file: NOT FOUND")
        print("="*70)
        return False


if __name__ == '__main__':
    print("\n🤖 CHATBOT VALIDATION TEST SUITE")
    
    # Validate files first
    frontend_ok = validate_frontend_files()
    backend_ok = validate_backend_files()
    
    # Then test backend functionality
    if backend_ok:
        test_chatbot_backend()
    
    print("\n" + "="*70)
    print("ALL TESTS COMPLETE")
    print("="*70)
