def test_products_are_listed(logged_in):
    assert b'iPhone 17 Pro' in logged_in.get('/dashboard').data

def test_category_filter(logged_in):
    response=logged_in.get('/dashboard?category=Grocery')
    assert b'Fresh Grocery Box' in response.data and b'iPhone 17 Pro' not in response.data
