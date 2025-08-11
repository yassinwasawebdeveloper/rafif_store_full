from app import create_app, db
from models import User

app = create_app()
app.app_context().push()

admin = User(username='yassineslam', email='yassineslam@gmail.com')
admin.set_password('15061510nr') 
admin.is_admin = True

db.session.add(admin)
db.session.commit()

print("Admin user created:", admin.username, admin.email)
