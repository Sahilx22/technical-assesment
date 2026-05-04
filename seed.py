"""Run with: python seed.py"""
import asyncio
from datetime import datetime, timezone

import bcrypt
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.auth.models import User
from app.product.models import Product
from app.item.models import Item


def _hash(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


USERS = [
    {"email": "admin@example.com",   "username": "admin",   "password": "admin1234",  "role": "admin"},
    {"email": "sahil@example.com",   "username": "sahil",   "password": "sahil1234",  "role": "user"},
    {"email": "priya@example.com",   "username": "priya",   "password": "priya1234",  "role": "user"},
]

PRODUCTS = [
    {
        "product_name": "Wireless Bluetooth Headphones",
        "created_by": "admin",
        "items": [{"quantity": 50}, {"quantity": 20}],
    },
    {
        "product_name": "Mechanical Keyboard",
        "created_by": "sahil",
        "items": [{"quantity": 15}],
    },
    {
        "product_name": "USB-C Hub 7-in-1",
        "created_by": "sahil",
        "items": [{"quantity": 100}, {"quantity": 35}, {"quantity": 10}],
    },
    {
        "product_name": "Ergonomic Office Chair",
        "created_by": "priya",
        "items": [{"quantity": 8}],
    },
    {
        "product_name": "4K Monitor 27-inch",
        "created_by": "admin",
        "items": [{"quantity": 25}, {"quantity": 5}],
    },
]


async def seed() -> None:
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    factory = async_sessionmaker(bind=engine, expire_on_commit=False)

    async with factory() as session:
        # Clear existing seed data to make script idempotent
        await session.execute(text("DELETE FROM item"))
        await session.execute(text("DELETE FROM product"))
        await session.execute(text("DELETE FROM users"))
        await session.commit()

        # Insert users
        users: dict[str, User] = {}
        for u in USERS:
            user = User(
                email=u["email"],
                username=u["username"],
                hashed_password=_hash(u["password"]),
                role=u["role"],
                is_active=True,
            )
            session.add(user)
            users[u["username"]] = user

        await session.flush()

        # Insert products + items
        now = datetime.now(timezone.utc)
        for p in PRODUCTS:
            product = Product(
                product_name=p["product_name"],
                created_by=p["created_by"],
                created_on=now,
            )
            session.add(product)
            await session.flush()

            for it in p["items"]:
                session.add(Item(product_id=product.id, quantity=it["quantity"]))

        await session.commit()

    await engine.dispose()
    print("Seed complete.")
    print("\nSample login credentials:")
    for u in USERS:
        print(f"  username={u['username']:<10}  password={u['password']}")


if __name__ == "__main__":
    asyncio.run(seed())
