"""Create an admin user. Run from project root: python scripts/create_admin.py"""
import os
import sys
import asyncio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


async def main():
    from backend.database import engine, AsyncSessionLocal, Base, init_db
    from backend.models.user import User, UserRole
    from backend.auth import hash_user_id, get_password_hash

    await init_db()
    email = input("Admin email: ").strip()
    password = input("Admin password: ").strip()
    if not email or not password:
        print("Email and password required.")
        return
    user_id = hash_user_id(email)
    async with AsyncSessionLocal() as db:
        from sqlalchemy import select
        r = await db.execute(select(User).where(User.id == user_id))
        if r.scalar_one_or_none():
            print("User already exists. Use login.")
            return
        user = User(
            id=user_id,
            email=email,
            hashed_password=get_password_hash(password),
            role=UserRole.admin,
        )
        db.add(user)
        await db.commit()
    print("Admin user created. You can log in at /login.")


if __name__ == "__main__":
    asyncio.run(main())
