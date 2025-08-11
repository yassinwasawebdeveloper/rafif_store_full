# Rafif Store - Flask (Luxury Perfume Store)

## Quick start

1. Create virtual environment and install requirements:

    python -m venv venv
    venv\Scripts\activate  # Windows
    source venv/bin/activate # macOS / Linux
    pip install -r requirements.txt

2. Copy `.env` and update SECRET_KEY if needed. The project expects `.env` present in project root.

3. Initialize the database:

    python -m flask db init
    python -m flask db migrate -m "initial"
    python -m flask db upgrade

   Or use the Flask shell to create tables:

    python
    >>> from app import create_app, db
    >>> app = create_app()
    >>> ctx = app.app_context(); ctx.push()
    >>> db.create_all()

4. Create an admin user (via Flask shell):

    from models import User
    u = User(username='admin', email='admin@example.com')
    u.set_password('password123')
    u.is_admin = True
    db.session.add(u); db.session.commit()

5. Run the app:

    flask run

## Add product (Admin)

1. Login with the admin account (created in step 4).
2. Go to `/admin` and click **Add Product**.
3. Fill `Name`, `Category`, `Description`, `Price` and choose an **Image** file.
4. Submit — the image will be uploaded to `static/uploads` and the product saved.

## Notes

- Uploaded images are stored in `static/uploads` with a unique filename.
- Max upload size is 5 MB. Allowed types: png, jpg, jpeg, webp, gif.
- This is a starter project. You can extend it with payments, user profiles, order management and more.

Enjoy! — built for you by ChatGPT
