from datetime import datetime, timedelta
from app.core.config import settings
from app.repositories.user_repository_mongo import UserRepository
from app.repositories.refresh_token_repository_mongo import RefreshTokenRepository
from app.utils.hash_utils import hash_password, verify_password
from app.utils.jwt_utils import generate_access_token, generate_refresh_token, verify_access_token, get_jti_from_token
from app.utils.refresh_token_utils import hash_refresh_token
from app.core.cache import cache_service

class AuthService:
    
    @staticmethod
    async def register(email: str, password: str):
        """Регистрация нового пользователя"""
        existing = await UserRepository.find_by_email(email)
        if existing:
            raise ValueError("Пользователь с таким email уже существует")
        
        password_hash = hash_password(password)
        user = await UserRepository.create(email, password_hash)
        
        return {"id": user.id, "email": user.email}
    
    @staticmethod
    async def login(email: str, password: str):
        """Вход пользователя"""
        user = await UserRepository.find_by_email(email)
        
        if not user or not user.password_hash:
            raise ValueError("Неверный email или пароль")
        
        if not verify_password(password, user.password_hash):
            raise ValueError("Неверный email или пароль")
        
        # Генерация токенов
        access_token, jti = generate_access_token(user.id)
        refresh_token = generate_refresh_token()
        refresh_token_hash = hash_refresh_token(refresh_token)
        expires_at = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_EXPIRES_DAYS)
        
        # Сохраняем Refresh Token
        await RefreshTokenRepository.save(user.id, refresh_token_hash, expires_at)
        
        # Сохраняем JTI в Redis
        if cache_service.is_available():
            cache_service.set(
                f"wp:auth:user:{user.id}:access:{jti}",
                "valid",
                ttl=settings.CACHE_TTL_JWT
            )
        
        return access_token, refresh_token, {"id": user.id, "email": user.email}
    
    @staticmethod
    async def refresh(old_refresh_token: str):
        """Обновление токенов"""
        token_hash = hash_refresh_token(old_refresh_token)
        stored_token = await RefreshTokenRepository.find_valid_by_hash(token_hash)
        
        if not stored_token:
            raise ValueError("Неверный или истекший refresh token")
        
        await RefreshTokenRepository.revoke(token_hash)
        
        new_access_token, new_jti = generate_access_token(stored_token.user_id)
        new_refresh_token = generate_refresh_token()
        new_token_hash = hash_refresh_token(new_refresh_token)
        expires_at = datetime.utcnow() + timedelta(days=settings.JWT_REFRESH_EXPIRES_DAYS)
        
        await RefreshTokenRepository.save(stored_token.user_id, new_token_hash, expires_at)
        
        # Сохраняем новый JTI в Redis
        if cache_service.is_available():
            cache_service.set(
                f"wp:auth:user:{stored_token.user_id}:access:{new_jti}",
                "valid",
                ttl=settings.CACHE_TTL_JWT
            )
        
        return new_access_token, new_refresh_token
    
    @staticmethod
    async def logout(refresh_token: str, access_token: str = None):
        """Выход из текущей сессии"""
        if refresh_token:
            token_hash = hash_refresh_token(refresh_token)
            await RefreshTokenRepository.revoke(token_hash)
        
        if access_token:
            jti = get_jti_from_token(access_token)
            if jti and cache_service.is_available():
                cache_service.delete_pattern(f"*:access:{jti}")
    
    @staticmethod
    async def logout_all(user_id: str):
        """Выход со всех устройств"""
        await RefreshTokenRepository.revoke_all_by_user(user_id)
        
        if cache_service.is_available():
            cache_service.delete_pattern(f"wp:auth:user:{user_id}:access:*")
    
    @staticmethod
    async def get_user_from_access_token(access_token: str):
        """Получение пользователя из Access Token"""
        payload = verify_access_token(access_token)
        if not payload:
            return None
        
        user = await UserRepository.find_by_id(payload['user_id'])
        if not user or user.deleted_at:
            return None
        
        # Убеждаемся, что id преобразован в строку
        return {"id": str(user.id), "email": user.email}
    
    @staticmethod
    async def is_token_valid_in_redis(access_token: str) -> bool:
        """Проверка, не отозван ли токен через Redis"""
        jti = get_jti_from_token(access_token)
        if not jti or not cache_service.is_available():
            return True
        
        keys = cache_service.client.keys(f"*:access:{jti}")
        return len(keys) > 0