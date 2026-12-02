def test_registration_valid(client):
    response=client.post('/register',data={'name':'Taylor','email':'taylor@example.com','password':'ValidPass9'},follow_redirects=True)
    assert b'Account created' in response.data

def test_registration_rejects_short_password(client):
    response=client.post('/register',data={'name':'T','email':'bad','password':'tiny'})
    assert b'valid email' in response.data
