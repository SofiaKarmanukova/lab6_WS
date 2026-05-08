from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

class MongoDB:
    client: AsyncIOMotorClient = None
    db = None

    async def connect(self):
        """Устанавливает соединение с MongoDB"""
        self.client = AsyncIOMotorClient(settings.MONGO_URI)
        self.db = self.client.get_default_database()
        # Проверка подключения
        await self.client.admin.command('ping')
        print("MongoDB connected successfully")
        return self.db

    async def disconnect(self):
        """Закрывает соединение с MongoDB"""
        if self.client:
            self.client.close()
            print("MongoDB disconnected")

# Глобальный экземпляр
mongo = MongoDB()

async def get_db():
    """Возвращает объект базы данных для использования в репозиториях"""
    return mongo.db