def test_checkout_creates_order(logged_in):
    logged_in.post('/api/cart/1')
    response=logged_in.post('/checkout',follow_redirects=True)
    assert b'Order #1' in response.data and b'Confirmed' in response.data
