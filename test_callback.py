#!/usr/bin/env python
"""Test the /callback route"""
from app import create_app

app = create_app()
client = app.test_client()

# Test /callback route with fake code
print("Testing /callback route...")
response = client.get('/callback?code=test_code_12345')
print(f'Status code: {response.status_code}')
if response.status_code in [301, 302, 303, 307, 308]:
    print(f'Redirect to: {response.headers.get("Location")}')
elif response.status_code >= 400:
    print(f'Error response: {response.get_data(as_text=True)[:200]}')

# Test with session code_verifier
print("\n\nTesting /callback with session code_verifier...")
with client.session_transaction() as sess:
    sess['code_verifier'] = 'test_verifier_' + 'a' * 50

response = client.get('/callback?code=test_code_12345')
print(f'Status code: {response.status_code}')
if response.status_code in [301, 302, 303, 307, 308]:
    print(f'Redirect to: {response.headers.get("Location")}')
elif response.status_code >= 400:
    print(f'Error response: {response.get_data(as_text=True)[:200]}')
