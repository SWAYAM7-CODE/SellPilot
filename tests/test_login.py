def test_demo_user_can_login(client):
    response=client.post('/login',data={'email':'demo@sellpilot.local','password':'DemoPass123'},follow_redirects=True)
    assert b'Cart Products' in response.data

def test_invalid_login_shows_error(client):
    assert b'Invalid email' in client.post('/login',data={'email':'demo@sellpilot.local','password':'wrong'}).data
