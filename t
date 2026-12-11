[1mdiff --git a/backend/src/relay/core/token.py b/backend/src/relay/core/token.py[m
[1mindex a8737e6..79ad083 100644[m
[1m--- a/backend/src/relay/core/token.py[m
[1m+++ b/backend/src/relay/core/token.py[m
[36m@@ -29,11 +29,11 @@[m [mdef create_access_token(user_id: str | UUID) -> str:[m
 [m
     return token[m
 [m
[31m-def hash_refresh_token(token: str) -> str:[m
[32m+[m[32mdef hash_token(token: str) -> str:[m
     return hashlib.sha256(token.encode()).hexdigest()[m
 [m
[31m-def create_refresh_token() -> str:[m
[31m-    return secrets.token_urlsafe(64)[m
[32m+[m[32mdef create_opaque_token(nbytes: int = 64) -> str:[m
[32m+[m[32m    return secrets.token_urlsafe(nbytes)[m
 [m
 def decode_token(token: str, expected_type: str) -> dict:[m
     settings = get_settings()[m
[1mdiff --git a/backend/src/relay/services/auth.py b/backend/src/relay/services/auth.py[m
[1mindex 851d465..c6a3257 100644[m
[1m--- a/backend/src/relay/services/auth.py[m
[1m+++ b/backend/src/relay/services/auth.py[m
[36m@@ -11,8 +11,8 @@[m [mfrom relay.schemas.auth import RegisterRequest, LoginRequest[m
 from relay.core.security import hash_password, verify_password[m
 from relay.core.token import ([m
     create_access_token,[m
[31m-    create_refresh_token,[m
[31m-    hash_refresh_token,[m
[32m+[m[32m    create_opaque_token,[m
[32m+[m[32m    hash_token,[m
 )[m
 from relay.core.config import get_settings[m
 [m
[36m@@ -119,11 +119,11 @@[m [masync def login_user_service([m
     settings = get_settings()[m
 [m
     access_token = create_access_token(user.id)[m
[31m-    refresh_token = create_refresh_token()[m
[32m+[m[32m    refresh_token = create_opaque_token()[m
 [m
     refresh_token_record = RefreshToken([m
         user_id=user.id,[m
[31m-        token_hash=hash_refresh_token(refresh_token),[m
[32m+[m[32m        token_hash=hash_token(refresh_token),[m
         expires_at=datetime.now(timezone.utc)[m
         + timedelta(days=settings.refresh_token_expire_days),[m
     )[m
[36m@@ -143,7 +143,7 @@[m [masync def refresh_user_session([m
         refresh_token: str,[m
 ) -> tuple[User, str, str]:[m
 [m
[31m-    hashed_token = hash_refresh_token(refresh_token)[m
[32m+[m[32m    hashed_token = hash_token(refresh_token)[m
 [m
     result = await session.execute([m
         select(RefreshToken).where(RefreshToken.token_hash == hashed_token)[m
[36m@@ -206,11 +206,11 @@[m [masync def refresh_user_session([m
 [m
         settings = get_settings()[m
         new_access_token = create_access_token(user.id)[m
[31m-        new_refresh_token = create_refresh_token()[m
[32m+[m[32m        new_refresh_token = create_opaque_token()[m
 [m
         new_db_token = RefreshToken([m
             user_id= user.id,[m
[31m-            token_hash=hash_refresh_token(new_refresh_token),[m
[32m+[m[32m            token_hash=hash_token(new_refresh_token),[m
             expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)[m
         )[m
         session.add(new_db_token)[m
[36m@@ -226,7 +226,7 @@[m [masync def logout_user_service([m
         refresh_token: str,[m
 ) -> None:[m
 [m
[31m-    hashed_token = hash_refresh_token(refresh_token)[m
[32m+[m[32m    hashed_token = hash_token(refresh_token)[m
 [m
     result = await session.execute(select(RefreshToken).where(RefreshToken.token_hash == hashed_token))[m
     db_token = result.scalar_one_or_none()[m
[1mdiff --git a/backend/test_websocket.py b/backend/test_websocket.py[m
[1mdeleted file mode 100644[m
[1mindex 6fd6997..0000000[m
[1m--- a/backend/test_websocket.py[m
[1m+++ /dev/null[m
[36m@@ -1,15 +0,0 @@[m
[31m-import asyncio[m
[31m-import websockets[m
[31m-[m
[31m-ENDPOINT_ID = "13164d03-da73-485d-b84e-1f7623163d1f"[m
[31m-[m
[31m-async def main():[m
[31m-    url = f"ws://127.0.0.1:8000/api/ws/endpoints/{ENDPOINT_ID}"[m
[31m-[m
[31m-    async with websockets.connect(url) as websocket:[m
[31m-        print("Connected! Waiting for webhook events...")[m
[31m-[m
[31m-        message = await websocket.recv()[m
[31m-        print("Received:", message)[m
[31m-[m
[31m-asyncio.run(main())[m
