import os
from app import create_app, db, bcrypt
from app.models import User

app = create_app()

def create_default_admin():
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(email='admin@recruiter.com').first():
            hashed = bcrypt.generate_password_hash('admin123').decode('utf-8')
            admin = User(
                email='admin@recruiter.com',
                password_hash=hashed,
                name='Admin Recruiter',
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Default admin created: admin@recruiter.com / admin123")
        else:
            print("✅ Admin already exists")

if __name__ == '__main__':
    create_default_admin()
    app.run(debug=True, host='0.0.0.0', port=5000)
