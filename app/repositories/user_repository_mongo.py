from app.core.database_mongo import get_db
from app.models.mongo_user import UserDocument
from bson import ObjectId
from datetime import datetime
from typing import Optional

class UserRepository:
    
    @staticmethod
    async def find_by_email(email: str) -> Optional[UserDocument]:
        """Поиск пользователя по email"""
        db = await get_db()
        user = await db.users.find_one({"email": email, "deleted_at": None})
        if user:
            user["_id"] = str(user["_id"])
            return UserDocument(**user)
        return None
    
    @staticmethod
    async def find_by_id(user_id: str) -> Optional[UserDocument]:
        """Поиск пользователя по ID"""
        db = await get_db()
        try:
            from bson import ObjectId
            user = await db.users.find_one({"_id": ObjectId(user_id), "deleted_at": None})
            if user:
                user["_id"] = str(user["_id"])  # Преобразуем ObjectId в строку
                return UserDocument(**user)
        except:
            pass
        return None
    
    @staticmethod
    async def find_by_yandex_id(yandex_id: str) -> Optional[UserDocument]:
        """Поиск пользователя по yandex_id"""
        db = await get_db()
        user = await db.users.find_one({"yandex_id": yandex_id, "deleted_at": None})
        if user:
            user["_id"] = str(user["_id"])
            return UserDocument(**user)
        return None
    
    @staticmethod
    async def create(email: str, password_hash: str = None, yandex_id: str = None) -> UserDocument:
        """Создание нового пользователя"""
        db = await get_db()
        user = {
            "email": email,
            "password_hash": password_hash,
            "yandex_id": yandex_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        result = await db.users.insert_one(user)
        user["_id"] = str(result.inserted_id)
        return UserDocument(**user)
    
    @staticmethod
    async def update_password(user_id: str, password_hash: str) -> bool:
        """Обновление пароля пользователя"""
        db = await get_db()
        result = await db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"password_hash": password_hash, "updated_at": datetime.utcnow()}}
        )
        return result.modified_count > 0
    
    @staticmethod
    async def soft_delete(user_id: str) -> bool:
        """Мягкое удаление пользователя"""
        db = await get_db()
        result = await db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"deleted_at": datetime.utcnow()}}
        )
        return result.modified_count > 0