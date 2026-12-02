def test_search_by_product_name(logged_in):
    response=logged_in.get('/dashboard?q=OnePlus')
    assert b'OnePlus 13' in response.data and b'iPhone 17 Pro' not in response.data
