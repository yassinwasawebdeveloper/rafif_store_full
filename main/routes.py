from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import Product, Order
from app import db
import json

main_bp = Blueprint('main', __name__, template_folder='templates')

@main_bp.route('/')
def index():
    q = request.args.get('q','').strip()
    category = request.args.get('category','').strip()
    products = Product.query.order_by(Product.created_at.desc()).all()
    if q:
        products = [p for p in products if q.lower() in p.name.lower() or (p.description and q.lower() in p.description.lower())]
    if category:
        products = [p for p in products if p.category and category.lower() in p.category.lower()]
    return render_template('index.html', products=products, q=q, category=category)

@main_bp.route('/product/<int:pid>')
def product_detail(pid):
    p = Product.query.get_or_404(pid)
    return render_template('product.html', product=p)

# Cart simple implementation stored in session
@main_bp.route('/cart')
def cart():
    cart = session.get('cart', {})
    items = []
    total = 0.0
    for pid, qty in cart.items():
        prod = Product.query.get(int(pid))
        if prod:
            items.append({'product':prod, 'qty':qty, 'subtotal': prod.price * qty})
            total += prod.price * qty
    return render_template('cart.html', items=items, total=total)

@main_bp.route('/cart/add/<int:pid>', methods=['POST'])
def cart_add(pid):
    qty = int(request.form.get('qty',1))
    cart = session.get('cart', {})
    cart[str(pid)] = cart.get(str(pid), 0) + qty
    session['cart'] = cart
    flash('Added to cart.', 'success')
    return redirect(url_for('main.cart'))

@main_bp.route('/cart/remove/<int:pid>', methods=['POST'])
def cart_remove(pid):
    cart = session.get('cart', {})
    cart.pop(str(pid), None)
    session['cart'] = cart
    flash('Removed from cart.', 'info')
    return redirect(url_for('main.cart'))

@main_bp.route('/checkout', methods=['GET','POST'])
def checkout():
    from flask import request
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        address = request.form.get('address')
        cart = session.get('cart', {})
        items = []
        total = 0
        for pid, qty in cart.items():
            prod = Product.query.get(int(pid))
            if prod:
                items.append({'id':prod.id, 'name':prod.name, 'price':prod.price, 'qty':qty})
                total += prod.price * qty
        order = Order(name=name, phone=phone, address=address, items=json.dumps(items), total=total)
        db.session.add(order)
        db.session.commit()
        session['cart'] = {}
        flash('Order placed. We will contact you soon.', 'success')
        return redirect(url_for('main.index'))
    return render_template('checkout.html')
