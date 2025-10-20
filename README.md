# AuthAthorApp - Система аутентификации и авторизации

## Описание

Backend-приложение с собственной системой аутентификации и авторизации на основе ролей (RBAC). Реализовано на FastAPI + PostgreSQL + SQLAlchemy.

## Архитектура системы доступа

### Ролевая модель (RBAC)

Система использует ролевую модель доступа с тремя уровнями:

- **`admin`** - полный доступ ко всем ресурсам
- **`manager`** - доступ к управлению каталогом + личные данные
- **`guest`** - доступ только к чтению каталога + личные данные

### Схема базы данных

#### Таблица `user`
```sql
CREATE TABLE user (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role role_enum NOT NULL DEFAULT 'guest',
    is_active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TYPE role_enum AS ENUM ('admin', 'manager', 'guest');
```

#### Таблица `item` (каталог)
```sql
CREATE TABLE item (
    id SERIAL PRIMARY KEY,
    item_name VARCHAR(100) NOT NULL,
    item_description TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Правила доступа к ресурсам

#### Каталог (`/catalog`)

| Эндпоинт | Метод | Доступ | Описание |
|----------|-------|--------|----------|
| `/` | GET | Публичный | Получить все товары |
| `/{item_id}` | GET | Публичный | Получить товар по ID |
| `/create_item` | POST | Manager, Admin | Создать товар |
| `/update_item/{item_id}` | PUT | Manager, Admin | Обновить товар |
| `/delete/{item_id}` | DELETE | Manager, Admin | Удалить товар |

#### Пользователи (`/auth`)

| Эндпоинт | Метод | Доступ | Описание |
|----------|-------|--------|----------|
| `/register/` | POST | Публичный | Регистрация нового пользователя |
| `/login/` | POST | Публичный | Вход в систему |
| `/logout/` | POST | Активный пользователь | Выход из системы |
| `/me/` | GET | Активный пользователь | Получить свой профиль |
| `/me/update` | PATCH | Активный пользователь | Обновить свой профиль |
| `/me/delete` | PATCH | Активный пользователь | Мягкое удаление аккаунта |
| `/all_users/` | GET | Admin | Получить всех пользователей |
| `/update_user/{user_id}` | PUT | Admin | Обновить пользователя (админ) |
| `/auth/delete/{user_id}` | DELETE | Admin | Удалить пользователя |

### Система безопасности

#### Двухуровневая защита `is_active`

1. **В `authenticate_user`** - блокирует логин удаленных пользователей
2. **В `get_current_active_user`** - дополнительная проверка для защищенных эндпоинтов

#### JWT-аутентификация

- Токены хранятся в HTTP-only cookies
- Срок действия: 30 дней
- Алгоритм: HS256
- Поле `sub` содержит ID пользователя

#### Хеширование паролей

- Алгоритм: bcrypt
- Автоматическая соль
- Проверка при аутентификации

## API Документация

### Аутентификация

#### Регистрация
```http
POST /auth/register/
Content-Type: application/json

{
    "name": "Иван Иванов",
    "email": "ivan@example.com",
    "password": "password123",
    "password_confirm": "password123"
}
```

#### Вход
```http
POST /auth/login/
Content-Type: application/json

{
    "email": "ivan@example.com",
    "password": "password123"
}
```

### Управление каталогом (требует авторизации)

#### Создание товара
```http
POST /catalog/create_item
Authorization: Cookie: users_access_token=<jwt_token>
Content-Type: application/json

{
    "item_name": "Новый товар",
    "item_description": "Описание товара"
}
```

## Коды ошибок

- **401 Unauthorized** - пользователь не авторизован
- **403 Forbidden** - недостаточно прав доступа
- **409 Conflict** - пользователь уже существует / email занят
- **404 Not Found** - ресурс не найден

## Технологии

- **FastAPI** - веб-фреймворк
- **PostgreSQL** - база данных
- **SQLAlchemy** - ORM
- **Alembic** - миграции
- **PyJWT** - JWT токены аутентификации
- **bcrypt** - хеширование паролей
- **Pydantic** - валидация данных
- **Poetry** - управление зависимостями

## Установка и запуск

### Docker Deployment (рекомендуется)

1. Настроить переменные окружения:
```bash
# Создать .env файл с настройками
cat > .env << 'EOF'
DB_HOST=postgres
DB_PORT=5432
DB_NAME=authathorapp
DB_USER=postgres
DB_PASSWORD=password
SECRET_KEY=your-super-secret-key-change-in-production-min-32-chars
ALGORITHM=HS256
EOF

# Отредактировать .env файл - изменить пароли и секретные ключи
nano .env
```

2. Запустить все сервисы:
```bash
docker-compose up -d
```

3. Проверить статус:
```bash
docker-compose ps
```

4. Проверить логи:
```bash
docker-compose logs -f app
docker-compose logs migrations
docker-compose logs loaddata
```

5. **API доступен на:** http://localhost:8000
6. **Swagger UI:** http://localhost:8000/docs

### Локальная разработка

1. Установка зависимостей:
```bash
poetry install
```

2. Настройка переменных окружения в `.env`:
```
DB_HOST=localhost
DB_PORT=5433
DB_NAME=authathorapp
DB_USER=postgres
DB_PASSWORD=password
SECRET_KEY=your-super-secret-key-change-in-production-min-32-chars
ALGORITHM=HS256
```

3. Запуск миграций:
```bash
alembic upgrade head
```

4. Загрузка тестовых данных:
```bash
python load_testdata.py
```

5. Запуск приложения:
```bash
uvicorn app.main:app --reload
```

## Тестовые данные

После запуска через Docker или выполнения `python load_testdata.py` автоматически загружаются:

- **admin@example.com** / admin123 (admin)
- **manager@example.com** / manager123 (manager)
- **guest@example.com** / guest123 (guest)
- **deleted@example.com** / deleted123 (неактивный пользователь)

Данные загружаются из файла `db_loaddata.json`

## Особенности реализации

1. **Собственная система авторизации** - не использует встроенные возможности фреймворка
2. **Гибкая ролевая модель** - легко расширяется новыми ролями
3. **Двухуровневая защита** - проверка активности на уровне аутентификации и авторизации
4. **Мягкое удаление** - пользователи деактивируются, но остаются в БД
5. **Валидация данных** - Pydantic схемы с кастомными валидаторами
6. **Безопасность** - HTTP-only cookies, bcrypt, PyJWT
7. **Современные зависимости** - PyJWT вместо python-jose для лучшей поддержки
