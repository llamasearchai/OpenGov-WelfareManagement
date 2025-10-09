"""FastAPI web application for OpenGov-WelfareManagement."""

import re
import time
from collections import defaultdict
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta

import bleach
import uvicorn
from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import (
    HTTPBasic,
    HTTPBearer,
    OAuth2PasswordBearer,
    OAuth2PasswordRequestForm,
)
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, Field, validator
from starlette.middleware.base import BaseHTTPMiddleware

from ..core.config import get_settings
from ..core.database import DatabaseManager
from ..services.agent_service import AgentService
from ..storage.item_storage import InvestigationStorage

# JWT Configuration
SECRET_KEY = "your-secret-key-change-in-production"  # Should be from environment
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_users_db() -> dict:
    """Get users database with lazy password hashing."""
    return {
        "admin": {
            "id": "1",
            "username": "admin",
            "password_hash": "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYU5mKj7QkW",  # admin123
            "role": "admin",
            "created_at": datetime.now(UTC),
            "is_active": True
        }
    }


# User store (in production, use proper database)
USERS_DB = get_users_db()

# Security models
class UserCredentials(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)

class User(BaseModel):
    id: str
    username: str
    role: str = "user"
    created_at: datetime
    is_active: bool = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600

class TokenData(BaseModel):
    username: str | None = None

# Pydantic models with validation
class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200, description="Item name")
    description: str = Field(..., min_length=1, max_length=1000, description="Item description")

    @validator('name', 'description')
    def sanitize_input(cls, v):
        """Sanitize input to prevent XSS and other attacks."""
        if isinstance(v, str):
            # Remove null bytes and control characters
            v = v.replace('\x00', '').replace('\r', '').replace('\n', ' ')

            # Basic sanitization - remove potentially dangerous characters

            # Use bleach for comprehensive HTML sanitization
            v = bleach.clean(v, tags=[], attributes={}, strip=True)

            # Remove potential script patterns
            v = re.sub(r'(javascript|vbscript|on\w+)\s*:', '', v, flags=re.IGNORECASE)

            # Trim whitespace and limit length
            v = v.strip()
            if len(v) > 1000:  # Reasonable limit
                v = v[:1000] + "..."

        return v

class Item(ItemCreate):
    id: str
    created_at: str
    updated_at: str

class AnalysisRequest(BaseModel):
    prompt: str = Field(..., min_length=10, max_length=2000, description="Analysis prompt")
    model: str = Field(default="ollama", pattern="^(openai|ollama)$", description="AI provider")

    @validator('prompt')
    def validate_prompt(cls, v):
        """Validate prompt content."""
        if not v.strip():
            raise ValueError('Prompt cannot be empty')
        return v.strip()

class AnalysisResponse(BaseModel):
    result: dict
    provider: str
    model: str


# FastAPI app
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("Starting OpenGov-WelfareManagement FastAPI application...")
    yield
    # Shutdown
    print("Shutting down OpenGov-WelfareManagement FastAPI application...")

app = FastAPI(
    title="OpenGov-WelfareManagement API",
    description="Domain-specific API for welfareintegrity management",
    version="1.0.0",
    lifespan=lifespan
)

# Security Headers Middleware
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

        return response

# Add CORS middleware - SECURITY: Restrict origins for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8001",  # For Datasette
        "http://127.0.0.1:8001",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    max_age=86400,  # Cache preflight for 24 hours
)

# Rate Limiting Middleware
class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests = defaultdict(list)

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"

        # Clean old requests (older than 1 minute)
        now = time.time()
        self.requests[client_ip] = [
            req_time for req_time in self.requests[client_ip]
            if now - req_time < 60
        ]

        # Check rate limit
        if len(self.requests[client_ip]) >= self.requests_per_minute:
            return Response(
                content='{"detail": "Rate limit exceeded"}',
                status_code=429,
                headers={"Content-Type": "application/json"}
            )

        # Add current request
        self.requests[client_ip].append(now)

        response = await call_next(request)
        return response

# Add security headers middleware
app.add_middleware(SecurityHeadersMiddleware)

# Add rate limiting middleware
app.add_middleware(RateLimitMiddleware, requests_per_minute=60)

# Dependencies
def get_db_manager():
    return DatabaseManager()

def get_investigation_storage():
    return InvestigationStorage()

def get_agent_service():
    return AgentService()


# Security dependencies
security = HTTPBasic()
bearer_security = HTTPBearer()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)

def authenticate_user(username: str, password: str) -> User | None:
    """Authenticate a user with username and password."""
    if username not in USERS_DB:
        return None

    user_dict = USERS_DB[username]
    if not verify_password(password, user_dict["password_hash"]):
        return None

    return User(**user_dict)

def get_user_by_username(username: str) -> User | None:
    """Get a user by username without password verification."""
    if username not in USERS_DB:
        return None

    user_dict = USERS_DB[username]
    return User(**user_dict)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    """Create JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> str | None:
    """Verify JWT token and return username."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
        return username
    except JWTError:
        return None

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """Get current authenticated user from JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    username = verify_token(token)
    if username is None:
        raise credentials_exception
    user = get_user_by_username(username)
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)):
    """Get current active user."""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


# Routes

@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """OAuth2 compatible token login."""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer", expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60)

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "OpenGov-WelfareManagement",
        "version": "1.0.0",
        "description": "Domain-specific API for welfareintegrity management",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "OpenGov-WelfareManagement",
        "version": "1.0.0"
    }

@app.get("/api/items", response_model=list[Item])
async def list_items(
    limit: int = Query(10, ge=1, le=100, description="Number of items to return"),
    offset: int = Query(0, ge=0, description="Number of items to skip"),
    storage: InvestigationStorage = Depends(get_investigation_storage)
):
    """List items with pagination."""
    try:
        items = storage.list_items(limit=limit, offset=offset)
        return items
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/items", response_model=Item)
async def create_item(
    item: ItemCreate,
    storage: InvestigationStorage = Depends(get_investigation_storage),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new item."""
    try:

        from ..models.item import ItemCreate as ItemCreateModel

        # Create item model
        item_create = ItemCreateModel(
            name=item.name,
            description=item.description
        )
        created_item = storage.create_item(item_create)
        return created_item
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/items/{item_id}", response_model=Item)
async def get_item(
    item_id: str,
    storage: InvestigationStorage = Depends(get_investigation_storage)
):
    """Get a specific item by ID."""
    try:
        item = storage.get_item(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        return item
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/items/{item_id}", response_model=Item)
async def update_item(
    item_id: str,
    item_update: ItemCreate,
    storage: InvestigationStorage = Depends(get_investigation_storage)
):
    """Update an existing item."""
    try:
        updates = {
            "name": item_update.name,
            "description": item_update.description,
            "updated_at": datetime.now(UTC).isoformat()
        }
        updated = storage.update_item(item_id, updates)
        if not updated:
            raise HTTPException(status_code=404, detail="Item not found")
        return storage.get_item(item_id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/items/{item_id}")
async def delete_item(
    item_id: str,
    storage: InvestigationStorage = Depends(get_investigation_storage)
):
    """Delete an item."""
    try:
        deleted = storage.delete_item(item_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Item not found")
        return {"message": "Item deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analysis", response_model=AnalysisResponse)
async def run_analysis(
    request: AnalysisRequest,
    agent_service: AgentService = Depends(get_agent_service),
    current_user: User = Depends(get_current_active_user)
):
    """Run AI analysis on given prompt."""
    try:
        result = await agent_service.run_analysis(
            request.prompt,
            model=request.model
        )
        return AnalysisResponse(
            result=result,
            provider=result.get("provider", "unknown"),
            model=result.get("model", request.model)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
async def get_stats(
    db_manager: DatabaseManager = Depends(get_db_manager)
):
    """Get database and system statistics."""
    try:
        # This would need to be implemented based on specific domain
        return {
            "service": "OpenGov-WelfareManagement",
            "version": "1.0.0",
            "items_count": 0,
            "last_updated": "2024-01-15T10:00:00"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Development server
if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run(
        "app:app",
        host=settings.datasette_host,
        port=settings.datasette_port + 1,  # Use next port
        reload=True,
        log_level="info"
    )