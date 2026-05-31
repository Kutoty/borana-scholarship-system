from app import app, db, User
from werkzeug.security import generate_password_hash

with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        new_admin = User(
            username='admin',
            password=generate_password_hash('borana2026'),
            role='admin'
        )
        db.session.add(new_admin)
        db.session.commit()
        print("✅ Admin user created! Username: admin | Password: borana2026")
    else:
        print("Admin already exists")