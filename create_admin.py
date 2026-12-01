
from getpass import getpass

from app import app
from models import db, User


def create_admin():

    print("\n--- FloDesk Admin Setup ---")

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()

    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not name or not email:
        print("Name and email are required.")
        return

    if len(password) < 12:
        print("Admin password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    with app.app_context():

        admin = User.query.filter_by(email=email).first()

        if admin:
            admin.name = name
            admin.role = "admin"
            admin.set_password(password)

        else:
            admin = User(
                name=name,
                email=email,
                role="admin"
            )

            admin.set_password(password)

            db.session.add(admin)

        db.session.commit()

        print("\nAdmin account created successfully!")
        print("Admin email:", email)


if __name__ == "__main__":
    create_admin()
