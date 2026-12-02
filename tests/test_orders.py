def test_orders_page_requires_login(client):
    assert client.get('/orders').status_code==302
