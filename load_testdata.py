#!/usr/bin/env python3
"""Load seed users and catalog items from db_loaddata.json if DB is empty."""

import asyncio
import json
from pathlib import Path
from app.database import async_session_maker
from app.users.models import User, Role
from app.catalog.models import Item
from app.users.auth import get_password_hash
from sqlalchemy import select


async def load_data() -> None:
    """Load test users and catalog items from JSON if no users exist.
    
    Skips loading when users are already present. Passwords are hashed
    before insert; roles are converted to ``Role`` enum values.
    
    Raises:
        Exception: Re-raises any error encountered during loading.
    """
    try:
        json_path = Path("db_loaddata.json")
        if not json_path.exists():
            print("❌ File db_loaddata.json not found!")
            return
        
        data = json.loads(json_path.read_text(encoding='utf-8'))
        print("📄 JSON loaded")
        
        async with async_session_maker() as session:
            result = await session.execute(select(User))
            existing_users = result.scalars().all()
            
            if existing_users:
                print("⚠️  User is exists, skip loading data...")
                return
            
            print("🚀 Starting test data loading...")
            
            users_created = 0
            for user_data in data["users"]:
                user_data["password"] = get_password_hash(user_data["password"])
                user_data["role"] = Role(user_data["role"])
                
                user = User(**user_data)
                session.add(user)
                users_created += 1
            
            items_created = 0
            for item_data in data["items"]:
                item = Item(**item_data)
                session.add(item)
                items_created += 1
            
            await session.commit()
            
            print(f"✅ Test data loaded!")
            print(f"   👥 users: {users_created}")
            print(f"   📦 goods: {items_created}")
            print("\n🔑 Login data:")
            for user_data in data["users"]:
                if user_data["is_active"]:
                    print(f"   {user_data['role']}: {user_data['email']} / {user_data['password']}")
            
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(load_data())
