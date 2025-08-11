import os, uuid
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from models import Product
from werkzeug.utils import secure_filename
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, TextAreaField, SubmitField
from wtforms.validators import DataRequired

admin_bp = Blueprint('admin', __name__, template_folder='templates/admin')

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not getattr(current_user, 'is_admin', False):
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

class ProductForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    category = StringField('Category')
    description = TextAreaField('Description')
    price = FloatField('Price', validators=[DataRequired()])
    submit = SubmitField('Save')

@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('admin/dashboard.html', products=products)

@admin_bp.route('/add', methods=['GET','POST'])
@login_required
@admin_required
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        file = request.files.get('image')
        filename = None
        if file:
            allowed = current_app.config['ALLOWED_IMAGE_EXTENSIONS']
            ext = file.filename.rsplit('.',1)[-1].lower() if '.' in file.filename else ''
            if ext not in allowed:
                flash('Invalid image type.', 'danger')
                return redirect(request.url)
            filename = secure_filename(file.filename)
            unique = f"{uuid.uuid4().hex}_{filename}"
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique)
            file.save(save_path)
            filename = unique
        p = Product(name=form.name.data, category=form.category.data, description=form.description.data, price=form.price.data, image=filename)
        db.session.add(p)
        db.session.commit()
        flash('Product created.', 'success')
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/add_product.html', form=form)

@admin_bp.route('/edit/<int:pid>', methods=['GET','POST'])
@login_required
@admin_required
def edit_product(pid):
    p = Product.query.get_or_404(pid)
    form = ProductForm(obj=p)
    if form.validate_on_submit():
        file = request.files.get('image')
        if file:
            allowed = current_app.config['ALLOWED_IMAGE_EXTENSIONS']
            ext = file.filename.rsplit('.',1)[-1].lower() if '.' in file.filename else ''
            if ext not in allowed:
                flash('Invalid image type.', 'danger')
                return redirect(request.url)
            filename = secure_filename(file.filename)
            unique = f"{uuid.uuid4().hex}_{filename}"
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique)
            file.save(save_path)
            # remove old image if exists
            try:
                if p.image:
                    old = os.path.join(current_app.config['UPLOAD_FOLDER'], p.image)
                    if os.path.exists(old): os.remove(old)
            except: pass
            p.image = unique
        p.name = form.name.data
        p.category = form.category.data
        p.description = form.description.data
        p.price = form.price.data
        db.session.commit()
        flash('Product updated.', 'success')
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/edit_product.html', form=form, product=p)

@admin_bp.route('/delete/<int:pid>', methods=['POST'])
@login_required
@admin_required
def delete_product(pid):
    p = Product.query.get_or_404(pid)
    try:
        if p.image:
            path = os.path.join(current_app.config['UPLOAD_FOLDER'], p.image)
            if os.path.exists(path): os.remove(path)
    except: pass
    db.session.delete(p)
    db.session.commit()
    flash('Product deleted.', 'info')
    return redirect(url_for('admin.dashboard'))
