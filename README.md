# Лабораторная работа №6: Переход с PostgreSQL на MongoDB

## Описание проекта

RESTful API для управления услугами SPA-салона с системой аутентификации и авторизации на основе JWT токенов, кешированием через Redis. В данной лабораторной работе произведена замена слоя персистентности с PostgreSQL на MongoDB.

### Цель работы
- Изучить принципы работы документоориентированных баз данных (NoSQL) на примере MongoDB.
- Освоить различия между реляционной СУБД (PostgreSQL) и документной СУБД (MongoDB).
- Получить практические навыки подключения MongoDB к веб-приложению.
- Реализовать миграцию слоя персистентности существующего приложения с PostgreSQL на MongoDB.

## Функциональность

### Лабораторная работа №2
- CRUD операции для услуг (создание, чтение, обновление, удаление)
- Пагинация списка услуг
- Мягкое удаление (soft delete)
- Валидация данных

### Лабораторная работа №3
- Регистрация и вход пользователей
- JWT аутентификация (Access Token + Refresh Token)
- Хеширование паролей с солью (bcrypt)
- HttpOnly cookies для безопасной передачи токенов
- Защита CRUD эндпоинтов через middleware
- Выход из системы (logout и logout-all)
- Обновление токенов через refresh token
- OAuth 2.0 вход через Яндекс (Yandex ID)

### Лабораторная работа №4
- Автоматическая документация API (Swagger UI / OpenAPI)
- Документация доступна только в режиме разработки (`/api/docs`)
- Интерактивное тестирование эндпоинтов через Swagger UI
- Примеры запросов и ответов для всех эндпоинтов

### Лабораторная работа №5
- Кеширование списка услуг в Redis (TTL 300 секунд)
- Инвалидация кеша при создании, обновлении и удалении услуг
- Хранение JTI (JWT ID) в Redis для мгновенного отзыва Access токенов
- Проверка JTI в middleware при каждом запросе

### Лабораторная работа №6
- **Замена PostgreSQL на MongoDB**
- Асинхронное подключение к MongoDB через Motor
- Документ-ориентированные модели данных (Beanie ODM)
- Сохранение всей бизнес-логики (CRUD, пагинация, soft delete)
- ID в формате ObjectId (строка)

## Технологический стек

| Технология | Назначение |
|------------|-----------|
| Python 3.11 | Язык программирования |
| FastAPI | Веб-фреймворк |
| MongoDB 6 | Документоориентированная база данных |
| Motor | Асинхронный драйвер MongoDB |
| Beanie | ODM для MongoDB |
| Redis 7 | Кеширование и хранение сессий |
| JWT (PyJWT) | Токены доступа |
| bcrypt | Хеширование паролей |
| Docker / Docker Compose | Контейнеризация |

## Запуск через Docker

### 1. Клонируйте репозиторий
```bash
git clone https://github.com/ваш_логин/lab6.git
cd lab6
```
### 2. Создайте файл переменных окружения
```bash
cp .env.example .env
```
### 3. Запустите приложение
```bash
docker-compose up --build
```
## Локальный запуск (без Docker)

### 1. Запустить MongoDB и Redis в Docker
```bash
docker-compose up -d mongo redis
```
### 2. Создать виртуальное окружение
```bash
python -m venv .venv
.venv\Scripts\activate
```
### 3. Установить зависимости
```bash
pip install -r requirements.txt
```
### 4. Запустить сервер
```bash
uvicorn app.main:app --reload
```
## Переменные окружения (.env.example)
```env
# MongoDB
MONGO_URI=mongodb://mongo:27017/spa_db

PORT=8000
APP_NAME="SPA Salon API"
ENVIRONMENT=development

JWT_ACCESS_SECRET=supersecretaccesstokenkey1234567890
JWT_REFRESH_SECRET=supersecretrefreshtokenkey0987654321
JWT_ACCESS_EXPIRES_MINUTES=15
JWT_REFRESH_EXPIRES_DAYS=7

YANDEX_CLIENT_ID=12d2dfd57e284f839df7db343baba588
YANDEX_CLIENT_SECRET=b80ddc5f728c493db850328fda757260
YANDEX_CALLBACK_URL=http://localhost:8000/auth/oauth/yandex/callback
O_AUTH_STATE_SECRET=random_string_for_state_encryption

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=redis_secure_password_change_in_prod
CACHE_TTL_DEFAULT=300
CACHE_TTL_JWT=900
```
## База данных (MongoDB)

В проекте используется MongoDB. В отличие от PostgreSQL, здесь не требуются миграции (Alembic). 
Коллекции создаются автоматически при первом сохранении документа через Beanie ODM.

### Полезные команды MongoDB

```bash
# Подключиться к MongoDB
docker exec -it fastapi_spa_mongo mongosh

# Показать все базы данных
show dbs

# Переключиться на базу данных spa_db
use spa_db

# Показать все коллекции
show collections

# Посмотреть всех пользователей
db.users.find().pretty()

# Посмотреть услуги
db.services.find().pretty()
```

## API Эндпоинты

### Документация API

Проект использует автоматическую документацию OpenAPI (Swagger).

| Режим | Доступность | URL |
|-------|-------------|-----|
| **Development** | Доступна | `http://localhost:8000/api/docs` |
| **Production** |  Недоступна (404) | — |

### Особенности документации:
- Все эндпоинты сгруппированы по тегам: `Authentication`, `services`
- Для каждого эндпоинта указаны возможные коды ответов (200, 201, 400, 401, 403, 404, 409)
- Приведены примеры запросов и ответов
- Защищённые эндпоинты отмечены значком замка 🔒
- Поддерживается тестирование через интерфейс Swagger UI

### Аутентификация (Лабораторная работа №3)

| Метод | URL | Описание | Доступ |
|-------|-----|----------|--------|
| POST | `/auth/register` | Регистрация пользователя | Public |
| POST | `/auth/login` | Вход (установка cookies) | Public |
| POST | `/auth/refresh` | Обновление токенов | Public |
| GET | `/auth/whoami` | Проверка статуса аутентификации | Private |
| POST | `/auth/logout` | Выход из текущей сессии | Private |
| POST | `/auth/logout-all` | Выход со всех устройств | Private |
| GET | `/auth/oauth/yandex` | Инициация входа через Яндекс | Public |
| GET | `/auth/oauth/yandex/callback` | Обработка callback от Яндекса | Public |

### Услуги (CRUD) (Лабораторная работа №2)

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/v1/services?page=1&limit=10` | Получить список услуг (с пагинацией) |
| GET | `/api/v1/services/{id}` | Получить услугу по ID |
| POST | `/api/v1/services` | Создать новую услугу |
| PUT | `/api/v1/services/{id}` | Полностью обновить услугу |
| PATCH | `/api/v1/services/{id}` | Частично обновить услугу |
| DELETE | `/api/v1/services/{id}` | Мягкое удаление услуги |

 Важно: Все эндпоинты /api/v1/services/* защищены аутентификацией. Требуется валидный Access Token в cookies.

 ## Сравнение PostgreSQL и MongoDB

| Характеристика | PostgreSQL | MongoDB |
|----------------|------------|---------|
| **Модель данных** | Таблицы, строки, колонки | Коллекции, документы JSON/BSON |
| **Схема** | Строгая (фиксированная) | Гибкая (динамическая) |
| **Связи** | JOIN через FOREIGN KEY | Встраивание (Embedding) или ссылки (References) |
| **Типы ID** | INTEGER, UUID, SERIAL | ObjectId (24-символьная строка) |
| **Транзакции** | Полная поддержка ACID | Поддержка с версии 4.0 (многодокументные) |
| **Масштабирование** | Вертикальное (увеличение мощности сервера) | Горизонтальное (Sharding) |
| **Язык запросов** | SQL (Structured Query Language) | Aggregation Pipeline, JSON-запросы |
| **Индексы** | B-Tree, GIN, GiST, BRIN, Hash | B-Tree, 2dsphere, Text, Hash, Geo |
| **Целостность данных** | Высокая (FOREIGN KEY, CHECK, NOT NULL) | Средняя (уникальные индексы, валидация схем) |
| **Скорость чтения** | Средняя | Высокая (при правильно спроектированной структуре) |
| **Скорость записи** | Средняя | Высокая |
| **Размер документа** | Ограничен размером строки (~1.6GB) | Ограничен 16MB на документ |
| **Типичные сценарии** | Сложные запросы, аналитика, финансы, отчеты | Большие объёмы данных, логи, каталоги, CMS |
| **Формат хранения** | Строки | BSON (Binary JSON) |

 ## Кеширование (Redis)

### Как работает кеширование:

| Ключ кеша | Данные | TTL | Инвалидация |
|-----------|--------|-----|-------------|
| `wp:services:list:page:{page}:limit:{limit}` | Список услуг с пагинацией | 300 сек | POST, PUT, PATCH, DELETE |
| `wp:auth:user:{id}:access:{jti}` | JTI Access токена | 900 сек | Logout, Logout-all |

### Проверка кеша через Redis CLI

```bash
# Подключиться к Redis
docker exec -it fastapi_spa_redis redis-cli --pass redis_secure_password_change_in_prod

# Посмотреть все ключи
KEYS 'wp:*'

# Получить значение ключа списка услуг
GET wp:services:list:page:1:limit:10
```

### Примеры запросов

## Аутентификация
1. Регистрация пользователя
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"12345678"}'
```
Ожидаемый ответ:
json
{
  "message": "Пользователь успешно зарегистрирован"
}

2. Вход (логин)
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"12345678"}' \
  -c cookies.txt
```
Ожидаемый ответ:
json
{
  "message": "Вход выполнен успешно",
  "user": {
    "id": "69fc908e68066fab16cae574",
    "email": "test@example.com"
  }
}

3. Проверка статуса аутентификации
```bash
curl -X GET http://localhost:8000/auth/whoami -b cookies.txt
```
Ожидаемый ответ:
json
{
  "user": {
    "id": "69fc908e68066fab16cae574",
    "email": "test@example.com"
  }
}

4. Обновление токенов
```bash
curl -X POST http://localhost:8000/auth/refresh -b cookies.txt -c cookies.txt
```
Ожидаемый ответ:
json
{
  "message": "Токены обновлены"
}

5. Выход из системы
```bash
curl -X POST http://localhost:8000/auth/logout -b cookies.txt
```
Ожидаемый ответ:
json
{
  "message": "Выход выполнен"
}

## Вход через Яндекс
Откройте в браузере:
```bash
http://localhost:8000/auth/oauth/yandex
```

## Услуги (требуется аутентификация)
1. Создание услуги
```bash
curl -X POST http://localhost:8000/api/v1/services \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Массаж спины",
    "description": "Расслабляющий массаж спины",
    "duration": 60,
    "price": 2500,
    "category": "massage",
    "status": "active"
  }' \
  -b cookies.txt
```
2. Получение списка с пагинацией
```bash
curl -X GET "http://localhost:8000/api/v1/services?page=1&limit=10" -b cookies.txt
```
Ожидаемый ответ:
json
{
  "data": [
    {
      "id": "69fc908e68066fab16cae575",
      "name": "Массаж спины",
      "description": "Расслабляющий массаж спины",
      "duration": 60,
      "price": 2500,
      "category": "massage",
      "status": "active",
      "created_at": "2026-05-07T13:16:16.125000",
      "updated_at": "2026-05-07T13:16:16.125000",
      "deleted_at": null
    }
  ],
  "meta": {
    "total": 1, 
    "page": 1,
    "limit": 10,
    "total_pages": 1
  }
}

3. Получение услуги по ID
```bash
curl -X GET http://localhost:8000/api/v1/services/69fc908e68066fab16cae575 -b cookies.txt
```
Ожидаемый ответ:
json
{
  "id": "69fc908e68066fab16cae575",
  "name": "Массаж спины",
  "description": "Расслабляющий массаж спины",
  "duration": 60,
  "price": 2500,
  "category": "massage",
  "status": "active",
  "created_at": "2026-05-07T13:16:16.125000",
  "updated_at": "2026-05-07T13:16:16.125000",
  "deleted_at": null
}

4. Частичное обновление услуги (PATCH)
```bash
curl -X PATCH http://localhost:8000/api/v1/services/69fc908e68066fab16cae575 \
  -H "Content-Type: application/json" \
  -d '{"price": 3000}' \
  -b cookies.txt
```
5. Полное обновление услуги (PUT)
```bash
curl -X PUT http://localhost:8000/api/v1/services/69fc908e68066fab16cae575 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Массаж спины премиум",
    "description": "Глубокий массаж спины",
    "duration": 90,
    "price": 3500,
    "category": "massage",
    "status": "active"
  }' \
  -b cookies.txt
```
6. Удаление услуги (soft delete)
```bash
curl -X DELETE http://localhost:8000/api/v1/services/69fc908e68066fab16cae575 -b cookies.txt
```
Ожидаемый ответ (204 No Content): (пустое тело ответа)

7. Проверка после удаления:
```bash
curl -X GET "http://localhost:8000/api/v1/services?page=1&limit=10" -b cookies.txt
```
8. Проверка в MongoDB:
```bash
docker exec -it fastapi_spa_mongo mongosh
use spa_db
db.services.find({"_id": ObjectId("69fc908e68066fab16cae575")})
```
Поле deleted_at заполнено датой удаления.

### Кеширование (проверка через Redis)

```bash
# После GET /services проверьте Redis
docker exec -it fastapi_spa_redis redis-cli --pass redis_secure_password_change_in_prod KEYS 'wp:*'

# Должен появиться ключ: wp:services:list:page:1:limit:10
```

### Безопасность
-Пароли хешируются с использованием bcrypt (уникальная соль для каждого пароля)
-Access и Refresh токены передаются через HttpOnly cookies
-JTI (JWT ID) хранятся в Redis для мгновенного отзыва токенов
-Redis защищён паролем
-Ключи кеша имеют префиксы wp:
-MongoDB защищён паролем (в production)

### Документация API
После запуска приложения документация доступна по адресам:
-	Swagger UI: http://localhost:8000/api/docs
-	ReDoc: http://localhost:8000/api/redoc

