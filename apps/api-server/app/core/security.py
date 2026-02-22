from fastapi import Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from pydantic import BaseModel
import jwt
from typing import Optional
from app.core.config import settings

# In NextAuth, if using JWT session strategy, we can decode the session token 
# if we share the NEXTAUTH_SECRET. Or we can just use a simple Bearer token 
# that the user generates from the dashboard and provides to the AE Plugin.

# For this MVP, let's support an API key via header or Bearer token.
# Let's say the web app issues an API key (which could just be a JWT signed by our backend, 
# or a simple token).

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token", auto_error=False)

class User(BaseModel):
    id: str
    email: Optional[str] = None

# Mock database of valid API keys for MVP testing
# Format: { "token": "user_id" }
# In a real app, this would be a database lookup.
VALID_API_KEYS = {
    "test_token_123": "user_test_1",
    "galika_dev_token": "dev_user_1"
}

def _user_from_api_key_or_token(api_key: Optional[str], token: Optional[str]) -> Optional[User]:
    if api_key and api_key in VALID_API_KEYS:
        return User(id=VALID_API_KEYS[api_key])
    if token:
        if token in VALID_API_KEYS:
            return User(id=VALID_API_KEYS[token])
        try:
            payload = jwt.decode(token, getattr(settings, "SECRET_KEY", "secret"), algorithms=["HS256"])
            user_id = payload.get("sub")
            if user_id:
                return User(id=user_id)
        except jwt.PyJWTError:
            pass
    return None


def get_current_user(
    api_key: str = Depends(api_key_header),
    token: str = Depends(oauth2_scheme)
) -> User:
    user = _user_from_api_key_or_token(api_key, token)
    if user:
        return user
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated. Provide valid X-API-Key or Authorization Bearer token.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user_or_token_query(
    api_key: str = Depends(api_key_header),
    token: str = Depends(oauth2_scheme),
    token_query: Optional[str] = Query(None, alias="token"),
) -> User:
    """Auth from header or from ?token= (for iframe preview which cannot send headers)."""
    user = _user_from_api_key_or_token(api_key, token or token_query)
    if user:
        return user
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated. Use X-API-Key, Bearer token, or ?token= for preview.",
        headers={"WWW-Authenticate": "Bearer"},
    )
