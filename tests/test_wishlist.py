def test_wishlist_toggle(logged_in):
    assert logged_in.post('/api/wishlist/1').get_json()['active'] is True
    assert logged_in.post('/api/wishlist/1').get_json()['active'] is False
