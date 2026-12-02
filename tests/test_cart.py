def test_add_update_and_remove_cart(logged_in):
    assert logged_in.post('/api/cart/1').status_code==200
    assert logged_in.patch('/api/cart/1',json={'quantity':2}).status_code==200
    assert b'$2680' in logged_in.get('/dashboard').data
    assert logged_in.delete('/api/cart/1').status_code==200

def test_invalid_quantity_rejected(logged_in):
    logged_in.post('/api/cart/1')
    assert logged_in.patch('/api/cart/1',json={'quantity':0}).status_code==400
