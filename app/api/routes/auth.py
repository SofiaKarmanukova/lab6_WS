from fastapi import APIRouter, Request, Response, HTTPException, Depends, Query
from fastapi.responses import RedirectResponse
from app.services.auth_service import AuthService
from app.services.oauth_service import OAuthService
from app.schemas.auth import RegisterRequest, LoginRequest, WhoamiResponse, UserResponse, MessageResponse
from app.utils.oauth_utils import generate_oauth_state

router = APIRouter(prefix="/auth", tags=["Authentication"])

oauth_states = {}

@router.post("/register", status_code=201, response_model=MessageResponse)
async def register(data: RegisterRequest):
    try:
        user = await AuthService.register(data.email, data.password)
        return MessageResponse(message="Пользователь успешно зарегистрирован")
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

@router.post("/login")
async def login(response: Response, data: LoginRequest):
    try:
        access_token, refresh_token, user = await AuthService.login(data.email, data.password)
        
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=15 * 60
        )
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=7 * 24 * 60 * 60
        )
        
        return {"message": "Вход выполнен успешно", "user": user}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.post("/refresh")
async def refresh(request: Request, response: Response):
    refresh_token = request.cookies.get('refresh_token')
    
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Не предоставлен refresh token")
    
    try:
        new_access_token, new_refresh_token = await AuthService.refresh(refresh_token)
        
        response.set_cookie(
            key="access_token",
            value=new_access_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=15 * 60
        )
        response.set_cookie(
            key="refresh_token",
            value=new_refresh_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=7 * 24 * 60 * 60
        )
        
        return {"message": "Токены обновлены"}
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))

@router.post("/logout")
async def logout(request: Request, response: Response):
    refresh_token = request.cookies.get('refresh_token')
    access_token = request.cookies.get('access_token')
    
    await AuthService.logout(refresh_token, access_token)
    
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    
    return {"message": "Выход выполнен"}

@router.post("/logout-all")
async def logout_all(request: Request, response: Response):
    access_token = request.cookies.get('access_token')
    if access_token:
        user = await AuthService.get_user_from_access_token(access_token)
        if user:
            await AuthService.logout_all(user['id'])
    
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    
    return {"message": "Выход со всех устройств выполнен"}

@router.get("/whoami", response_model=WhoamiResponse)
async def whoami(request: Request):
    access_token = request.cookies.get('access_token')
    
    if not access_token:
        raise HTTPException(status_code=401, detail="Не авторизован")
    
    user = await AuthService.get_user_from_access_token(access_token)
    
    if not user:
        raise HTTPException(status_code=401, detail="Не авторизован")
    
    return WhoamiResponse(user=UserResponse(**user))

@router.get("/oauth/yandex")
async def oauth_yandex():
    state = generate_oauth_state()
    oauth_states[state] = state
    auth_url = OAuthService.get_yandex_auth_url(state)
    return RedirectResponse(url=auth_url)

@router.get("/oauth/yandex/callback")
async def oauth_yandex_callback(
    code: str = Query(...),
    state: str = Query(...)
):
    stored_state = oauth_states.get(state)
    try:
        access_token, refresh_token, user = await OAuthService.handle_yandex_callback(
            code, state, stored_state
        )
        
        oauth_states.pop(state, None)
        
        response = RedirectResponse(url="/api/docs")
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=15 * 60
        )
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=7 * 24 * 60 * 60
        )
        
        return response
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))