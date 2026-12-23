
from app.models.user import User
from app.core.security import hash_password
from app.db.session import SessionLocal

admin_data = {
    "username": "admin",
    "email": "admin@example.com",
    "password": "admin123",
    "role": "admin"
}

db = SessionLocal()

try:
    if db.query(User).filter(User.email == admin_data["email"]).first():
        raise ValueError("Администратор с таким email уже существует")

    if db.query(User).filter(User.username == admin_data["username"]).first():
        raise ValueError("Администратор с таким username уже существует")

    admin_user = User(
        username=admin_data["username"],
        email=admin_data["email"],
        password_hash=hash_password(admin_data["password"]),
        role=admin_data["role"]
    )

    db.add(admin_user)
    db.commit()

    print("Администратор успешно создан")

except Exception as e:
    db.rollback()
    print(f"Ошибка при создании администратора: {e}")

finally:
    db.close()
