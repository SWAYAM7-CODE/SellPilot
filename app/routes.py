import json
import os
import subprocess
import sys
from datetime import datetime
from functools import wraps
from pathlib import Path
from flask import Blueprint, abort, current_app, flash, jsonify, redirect, render_template, request, send_from_directory, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from .database import get_db

bp = Blueprint('store', __name__)
ROOT = Path(__file__).resolve().parent.parent


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get('user_id'):
            flash('Please sign in to continue.', 'error')
            return redirect(url_for('store.login'))
        return view(*args, **kwargs)
    return wrapped


def cart_data(user_id):
    db = get_db()
    items = db.execute('''SELECT c.product_id, c.quantity, p.name, p.price, p.image, p.variant, p.stock
        FROM cart_items c JOIN products p ON p.id=c.product_id WHERE c.user_id=?''', (user_id,)).fetchall()
    subtotal = sum(item['price'] * item['quantity'] for item in items)
    discount = round(subtotal * .12, 2) if subtotal else 0
    return items, subtotal, discount, round(subtotal - discount, 2)


@bp.route('/')
def index():
    return redirect(url_for('store.dashboard') if session.get('user_id') else url_for('store.login'))


@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name, email, password = (request.form.get(k, '').strip() for k in ('name', 'email', 'password'))
        if len(name) < 2 or '@' not in email or len(password) < 8:
            flash('Use a name, valid email, and password of at least 8 characters.', 'error')
        else:
            try:
                db = get_db(); db.execute('INSERT INTO users (name,email,password) VALUES (?,?,?)', (name, email.lower(), generate_password_hash(password))); db.commit()
                flash('Account created. Please sign in.', 'success'); return redirect(url_for('store.login'))
            except Exception:
                flash('An account already exists for that email.', 'error')
    return render_template('auth.html', mode='register')


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = get_db().execute('SELECT * FROM users WHERE email=?', (request.form.get('email', '').lower().strip(),)).fetchone()
        if user and check_password_hash(user['password'], request.form.get('password', '')):
            session.clear(); session['user_id'] = user['id']; session['user_name'] = user['name']; return redirect(url_for('store.dashboard'))
        flash('Invalid email or password.', 'error')
    return render_template('auth.html', mode='login')


@bp.route('/logout')
def logout():
    session.clear(); flash('You have been signed out.', 'success'); return redirect(url_for('store.login'))


@bp.route('/dashboard')
@login_required
def dashboard():
    q, category = request.args.get('q', '').strip(), request.args.get('category', 'All Products')
    params = []
    sql = 'SELECT * FROM products WHERE 1=1'
    if q: sql += ' AND name LIKE ?'; params.append(f'%{q}%')
    if category not in ('All Products', 'Most Purchased'): sql += ' AND category=?'; params.append(category)
    products = get_db().execute(sql + ' ORDER BY id', params).fetchall()
    items, subtotal, discount, total = cart_data(session['user_id'])
    wished = {r['product_id'] for r in get_db().execute('SELECT product_id FROM wishlist WHERE user_id=?', (session['user_id'],))}
    return render_template('dashboard.html', products=products, cart=items, subtotal=subtotal, discount=discount, total=total, wished=wished, q=q, category=category)


@bp.post('/api/cart/<int:product_id>')
@login_required
def add_cart(product_id):
    db = get_db(); product = db.execute('SELECT id FROM products WHERE id=?', (product_id,)).fetchone()
    if not product: abort(404)
    db.execute('INSERT INTO cart_items(user_id,product_id,quantity) VALUES (?,?,1) ON CONFLICT(user_id,product_id) DO UPDATE SET quantity=quantity+1', (session['user_id'], product_id)); db.commit()
    return jsonify(ok=True, message='Added to cart')


@bp.patch('/api/cart/<int:product_id>')
@login_required
def update_cart(product_id):
    quantity = request.get_json(silent=True, force=True).get('quantity', 0)
    if not isinstance(quantity, int) or quantity < 1 or quantity > 20: return jsonify(ok=False, message='Quantity must be between 1 and 20.'), 400
    db = get_db(); db.execute('UPDATE cart_items SET quantity=? WHERE user_id=? AND product_id=?', (quantity, session['user_id'], product_id)); db.commit()
    return jsonify(ok=True)


@bp.delete('/api/cart/<int:product_id>')
@login_required
def remove_cart(product_id):
    db = get_db(); db.execute('DELETE FROM cart_items WHERE user_id=? AND product_id=?', (session['user_id'], product_id)); db.commit(); return jsonify(ok=True)


@bp.delete('/api/cart')
@login_required
def clear_cart():
    db=get_db(); db.execute('DELETE FROM cart_items WHERE user_id=?', (session['user_id'],)); db.commit(); return jsonify(ok=True)


@bp.post('/api/wishlist/<int:product_id>')
@login_required
def toggle_wishlist(product_id):
    db=get_db(); exists=db.execute('SELECT 1 FROM wishlist WHERE user_id=? AND product_id=?',(session['user_id'],product_id)).fetchone()
    if exists: db.execute('DELETE FROM wishlist WHERE user_id=? AND product_id=?',(session['user_id'],product_id)); active=False
    else: db.execute('INSERT INTO wishlist(user_id,product_id) VALUES (?,?)',(session['user_id'],product_id)); active=True
    db.commit(); return jsonify(ok=True, active=active)


@bp.post('/checkout')
@login_required
def checkout():
    items, _, _, total = cart_data(session['user_id'])
    if not items: flash('Your cart is empty.', 'error'); return redirect(url_for('store.dashboard'))
    db=get_db(); cur=db.execute('INSERT INTO orders(user_id,total) VALUES (?,?)',(session['user_id'],total))
    db.executemany('INSERT INTO order_items(order_id,product_id,quantity,price) VALUES (?,?,?,?)', [(cur.lastrowid,x['product_id'],x['quantity'],x['price']) for x in items])
    db.execute('DELETE FROM cart_items WHERE user_id=?',(session['user_id'],)); db.commit(); flash(f'Order #{cur.lastrowid} confirmed — payment of ${total:,.2f} simulated.', 'success'); return redirect(url_for('store.orders'))


@bp.route('/orders')
@login_required
def orders():
    rows=get_db().execute('SELECT * FROM orders WHERE user_id=? ORDER BY created_at DESC',(session['user_id'],)).fetchall(); return render_template('orders.html', orders=rows)


@bp.route('/testing')
@login_required
def testing():
    report = ROOT/'reports'/'latest.json'; data=json.loads(report.read_text()) if report.exists() else None
    return render_template('testing.html', result=data)


@bp.post('/testing/run')
@login_required
def run_tests():
    report_dir=ROOT/'reports'; report_dir.mkdir(exist_ok=True)
    cmd=[sys.executable, '-m', 'pytest', 'tests', '--html='+str(report_dir/'latest.html'), '--self-contained-html', '-q']
    done=subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=180)
    summary={'ran_at':datetime.now().strftime('%d %b %Y, %H:%M'), 'returncode':done.returncode, 'output':done.stdout[-5000:], 'total':0, 'passed':0, 'failed':0, 'skipped':0}
    import re
    match=re.search(r'(\d+) passed', done.stdout); summary['passed']=int(match.group(1)) if match else 0
    match=re.search(r'(\d+) failed', done.stdout); summary['failed']=int(match.group(1)) if match else 0
    match=re.search(r'(\d+) skipped', done.stdout); summary['skipped']=int(match.group(1)) if match else 0
    summary['total']=summary['passed']+summary['failed']+summary['skipped']; (report_dir/'latest.json').write_text(json.dumps(summary))
    return jsonify(summary)


@bp.route('/testing/report')
@login_required
def download_report():
    return send_from_directory(ROOT/'reports', 'latest.html', as_attachment=True)
