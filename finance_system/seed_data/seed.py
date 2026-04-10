"""
Seed script — populates the database with sample users and transactions.

Run: python -m seed_data.seed
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
import random

from app.database import SessionLocal, engine, Base
from app.models.user import User, Role
from app.models.transaction import Transaction, TransactionType, Category
from app.services.auth import hash_password

Base.metadata.create_all(bind=engine)

USERS = [
    {"username": "admin", "email": "admin@example.com", "password": "admin123", "full_name": "Admin User", "role": Role.ADMIN},
    {"username": "analyst", "email": "analyst@example.com", "password": "analyst123", "full_name": "Analyst User", "role": Role.ANALYST},
    {"username": "viewer", "email": "viewer@example.com", "password": "viewer123", "full_name": "Viewer User", "role": Role.VIEWER},
]

INCOME_CATS = [Category.SALARY, Category.FREELANCE, Category.INVESTMENT]
EXPENSE_CATS = [Category.FOOD, Category.TRANSPORT, Category.HOUSING, Category.UTILITIES, Category.ENTERTAINMENT, Category.HEALTHCARE, Category.SHOPPING, Category.EDUCATION]


def seed():
    db = SessionLocal()
    try:
        # Clear existing data
        db.query(Transaction).delete()
        db.query(User).delete()
        db.commit()

        created_users = []
        for u in USERS:
            user = User(
                username=u["username"],
                email=u["email"],
                hashed_password=hash_password(u["password"]),
                full_name=u["full_name"],
                role=u["role"],
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            created_users.append(user)
            print(f"  Created user: {user.username} ({user.role.value})")

        # Generate transactions for the admin user
        admin = created_users[0]
        base_date = datetime(2025, 1, 1)
        for i in range(60):
            is_income = random.random() < 0.35
            txn = Transaction(
                user_id=admin.id,
                amount=round(random.uniform(50, 5000) if is_income else random.uniform(5, 800), 2),
                type=TransactionType.INCOME if is_income else TransactionType.EXPENSE,
                category=random.choice(INCOME_CATS) if is_income else random.choice(EXPENSE_CATS),
                description=f"Sample transaction #{i+1}",
                date=base_date + timedelta(days=random.randint(0, 365)),
            )
            db.add(txn)

        db.commit()
        print(f"  Created 60 sample transactions for '{admin.username}'")
        print("\nSeed complete! Default credentials:")
        for u in USERS:
            print(f"  {u['role'].value:>8}: {u['username']} / {u['password']}")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
