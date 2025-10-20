#!/usr/bin/env python3
"""
Скрипт для загрузки тестовых данных из JSON файла в базу данных.
Используется в Docker контейнере для инициализации БД.
"""

import asyncio
import json
from pathlib import Path
from app.database import async_session_maker
from app.users.models import User, Role
from app.catalog.models import Item
from app.users.auth import get_password_hash
from sqlalchemy import select


async def load_data():
    """Загрузка тестовых данных из JSON файла"""
    try:
        # Читаем JSON файл
        json_path = Path("db_loaddata.json")
        if not json_path.exists():
            print("❌ Файл db_loaddata.json не найден!")
            return
        
        data = json.loads(json_path.read_text(encoding='utf-8'))
        print("📄 JSON файл прочитан успешно")
        
        async with async_session_maker() as session:
            # Проверяем, есть ли уже данные
            result = await session.execute(select(User))
            existing_users = result.scalars().all()
            
            if existing_users:
                print("⚠️  Пользователи уже существуют, пропускаем загрузку...")
                return
            
            print("🚀 Начинаем загрузку тестовых данных...")
            
            # Загрузка пользователей
            users_created = 0
            for user_data in data["users"]:
                # Хешируем пароль
                user_data["password"] = get_password_hash(user_data["password"])
                # Преобразуем строку роли в Enum
                user_data["role"] = Role(user_data["role"])
                
                user = User(**user_data)
                session.add(user)
                users_created += 1
            
            # Загрузка товаров
            items_created = 0
            for item_data in data["items"]:
                item = Item(**item_data)
                session.add(item)
                items_created += 1
            
            # Сохраняем в БД
            await session.commit()
            
            print(f"✅ Тестовые данные успешно загружены!")
            print(f"   👥 Пользователей: {users_created}")
            print(f"   📦 Товаров: {items_created}")
            print("\n🔑 Данные для входа:")
            for user_data in data["users"]:
                if user_data["is_active"]:
                    print(f"   {user_data['role']}: {user_data['email']} / {user_data['password']}")
            
    except Exception as e:
        print(f"❌ Ошибка при загрузке данных: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(load_data())
