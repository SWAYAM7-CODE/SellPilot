import sqlite3
from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


PRODUCTS = [
    ('iPhone 17 Pro', 'Mobile', 1340, 1400, 'https://images.unsplash.com/photo-1592286927505-1def25115558?auto=format&fit=crop&w=600&q=80', 'Silver', 8),
    ('vivo X300 5G', 'Mobile', 780, 825, 'https://images.unsplash.com/photo-1598327105666-5b89351aff97?auto=format&fit=crop&w=600&q=80', 'Black', 12),
    ('Samsung Galaxy S25 Ultra', 'Mobile', 1250, 1350, 'https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?auto=format&fit=crop&w=600&q=80', 'Titanium', 10),
    ('iPhone 17', 'Mobile', 780, 820, 'https://images.unsplash.com/photo-1695048133142-1a20484d2569?auto=format&fit=crop&w=600&q=80', 'Black', 11),
    ('iPhone Air', 'Mobile', 890, 930, 'https://images.unsplash.com/photo-1678685888221-cda773a3dcdb?auto=format&fit=crop&w=600&q=80', 'Blue', 9),
    ('OnePlus 13', 'Mobile', 750, 800, 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=600&q=80', 'White', 15),
    ('Fresh Grocery Box', 'Grocery', 42, 55, 'https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=600&q=80', 'Weekly box', 20),
    ('Urban Runner', 'Shoes', 95, 120, 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=600&q=80', 'Orange', 18),
    ('Lounge Chair', 'Furniture', 220, 275, 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?auto=format&fit=crop&w=600&q=80', 'Sand', 6),
]


def initialize():
    db = get_db()
    db.executescript('''
    CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, price REAL NOT NULL, original_price REAL NOT NULL, image TEXT NOT NULL, variant TEXT, stock INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS cart_items (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, product_id INTEGER NOT NULL, quantity INTEGER NOT NULL DEFAULT 1, UNIQUE(user_id, product_id));
    CREATE TABLE IF NOT EXISTS wishlist (user_id INTEGER NOT NULL, product_id INTEGER NOT NULL, PRIMARY KEY(user_id, product_id));
    CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, total REAL NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS order_items (id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL, product_id INTEGER NOT NULL, quantity INTEGER NOT NULL, price REAL NOT NULL);
    ''')
    if not db.execute('SELECT 1 FROM products LIMIT 1').fetchone():
        db.executemany('INSERT INTO products (name,category,price,original_price,image,variant,stock) VALUES (?,?,?,?,?,?,?)', PRODUCTS)
    if not db.execute('SELECT 1 FROM users WHERE email=?', ('demo@sellpilot.local',)).fetchone():
        db.execute('INSERT INTO users (name,email,password) VALUES (?,?,?)', ('Demo User', 'demo@sellpilot.local', generate_password_hash('DemoPass123')))
    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
