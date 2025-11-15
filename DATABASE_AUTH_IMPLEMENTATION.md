# Database & Authentication Implementation Plan

## Overview

Adding PostgreSQL database and user authentication to StrategyEvolve.

## Architecture Changes

### Before (Current)
```
User → API → In-Memory Dict → Lost on restart
```

### After (New)
```
User → Login → JWT Token → API → PostgreSQL → Persistent storage
                                    ├─ Users
                                    ├─ Strategies
                                    └─ Trades
```

## Implementation Steps

### 1. Database Setup ✓

**PostgreSQL Installation:**
```bash
# macOS
brew install postgresql@14
brew services start postgresql@14

# Create database
createdb strategyevolve

# Or using psql
psql postgres
CREATE DATABASE strategyevolve;
\q
```

**Database URL:**
```
postgresql://localhost/strategyevolve
# Or with credentials:
postgresql://username:password@localhost:5432/strategyevolve
```

### 2. Database Models

**Tables to Create:**

#### users
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

#### strategies
```sql
CREATE TABLE strategies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    params JSONB NOT NULL,
    metrics JSONB,
    generation INTEGER DEFAULT 0,
    parent_id UUID REFERENCES strategies(id),
    is_active BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### trades
```sql
CREATE TABLE trades (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    strategy_id UUID REFERENCES strategies(id) ON DELETE SET NULL,
    symbol VARCHAR(20) NOT NULL,
    trade_type VARCHAR(10) NOT NULL,
    quantity DECIMAL(15, 6) NOT NULL,
    price DECIMAL(15, 2) NOT NULL,
    source VARCHAR(50) NOT NULL,
    user_reasoning TEXT,
    pnl DECIMAL(15, 2),
    pnl_percentage DECIMAL(10, 4),
    timestamp TIMESTAMP DEFAULT NOW()
);
```

#### evolution_history
```sql
CREATE TABLE evolution_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    strategy_id UUID REFERENCES strategies(id) ON DELETE CASCADE,
    generation INTEGER NOT NULL,
    metrics JSONB NOT NULL,
    improvement DECIMAL(10, 4),
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 3. Authentication Flow

```
┌─────────────────────────────────────────────────────────────┐
│                  AUTHENTICATION FLOW                         │
└─────────────────────────────────────────────────────────────┘

REGISTRATION:
  POST /api/auth/register
    ↓
  Validate email/username
    ↓
  Hash password (bcrypt)
    ↓
  Create user in DB
    ↓
  Return user info (no password)

LOGIN:
  POST /api/auth/login
    ↓
  Find user by email/username
    ↓
  Verify password
    ↓
  Generate JWT token
    ↓
  Return { access_token, token_type: "bearer" }

PROTECTED ENDPOINTS:
  Request with Authorization: Bearer <token>
    ↓
  Verify JWT token
    ↓
  Extract user_id
    ↓
  Load user from DB
    ↓
  Proceed with request (user context available)
```

### 4. JWT Token Structure

```json
{
  "sub": "user_id_here",
  "email": "user@example.com",
  "exp": 1699999999,
  "iat": 1699900000
}
```

**Token Lifetime:** 7 days (configurable)

### 5. API Changes

**New Endpoints:**
- `POST /api/auth/register` - Create account
- `POST /api/auth/login` - Get JWT token
- `GET /api/auth/me` - Get current user
- `POST /api/auth/logout` - Invalidate token (optional)

**Updated Endpoints (now require auth):**
- All `/api/strategies/*` endpoints
- All `/api/trades/*` endpoints
- All `/api/evolution/*` endpoints

**Request Headers:**
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### 6. Security Features

**Password Hashing:**
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Hash password
hashed = pwd_context.hash("user_password")

# Verify password
is_valid = pwd_context.verify("user_password", hashed)
```

**JWT Tokens:**
```python
from jose import JWTError, jwt
from datetime import datetime, timedelta

SECRET_KEY = "your-secret-key-here"
ALGORITHM = "HS256"

# Create token
token = jwt.encode(
    {"sub": user_id, "exp": datetime.utcnow() + timedelta(days=7)},
    SECRET_KEY,
    algorithm=ALGORITHM
)

# Verify token
payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
```

### 7. Database Session Management

**Dependency Injection:**
```python
from sqlalchemy.orm import Session

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# In endpoints:
@router.get("/")
def read_items(db: Session = Depends(get_db)):
    items = db.query(Item).all()
    return items
```

### 8. Migration Strategy

**Alembic Setup:**
```bash
# Initialize migrations
cd backend
alembic init alembic

# Create migration
alembic revision --autogenerate -m "initial tables"

# Apply migration
alembic upgrade head
```

### 9. Frontend Changes

**Login Form:**
```tsx
// New page: src/pages/Login.tsx
- Email/username input
- Password input
- "Login" button
- "Register" link

// On successful login:
localStorage.setItem('token', response.access_token)
```

**Protected Routes:**
```tsx
// src/components/ProtectedRoute.tsx
- Check if token exists
- Redirect to /login if not authenticated
- Verify token with backend
```

**API Client Update:**
```tsx
// src/services/api.ts
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})
```

### 10. Data Isolation

**User-Specific Data:**
```python
# Before (shared)
strategies_db = {}  # All users see same strategies

# After (isolated)
def get_user_strategies(user_id: str, db: Session):
    return db.query(Strategy).filter(
        Strategy.user_id == user_id
    ).all()
```

**Fastino Integration:**
```python
# Before
user_id = "default_user"

# After
user_id = f"user_{current_user.id}"
```

## File Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── auth.py          # NEW: Login/register endpoints
│   │   ├── strategies.py    # UPDATED: Add auth dependency
│   │   ├── trades.py        # UPDATED: Add auth dependency
│   │   └── evolution.py     # UPDATED: Add auth dependency
│   ├── core/
│   │   ├── config.py        # UPDATED: Add DB URL, JWT secret
│   │   ├── database.py      # NEW: SQLAlchemy setup
│   │   └── security.py      # NEW: Password hashing, JWT
│   ├── models/
│   │   ├── database/        # NEW: SQLAlchemy models
│   │   │   ├── user.py
│   │   │   ├── strategy.py
│   │   │   └── trade.py
│   │   └── ...              # Existing Pydantic models
│   └── crud/                # NEW: Database operations
│       ├── user.py
│       ├── strategy.py
│       └── trade.py
├── alembic/                 # NEW: Database migrations
│   └── versions/
└── requirements.txt         # UPDATED: Add SQLAlchemy, etc.

frontend/
├── src/
│   ├── pages/
│   │   ├── Login.tsx        # NEW: Login page
│   │   ├── Register.tsx     # NEW: Register page
│   │   └── ...
│   ├── components/
│   │   ├── ProtectedRoute.tsx  # NEW: Auth guard
│   │   └── ...
│   └── services/
│       └── api.ts           # UPDATED: Add auth interceptor
```

## Implementation Order

1. ✅ **Update requirements.txt** - Add database packages
2. ⏳ **Install PostgreSQL** - Set up local database
3. ⏳ **Create database models** - SQLAlchemy models
4. ⏳ **Setup database connection** - Engine, SessionLocal
5. ⏳ **Create auth utilities** - Password hashing, JWT
6. ⏳ **Add auth endpoints** - Register, login
7. ⏳ **Update existing endpoints** - Add auth dependency
8. ⏳ **Create migrations** - Alembic setup
9. ⏳ **Test backend** - Postman/curl
10. ⏳ **Update frontend** - Login page, auth context
11. ⏳ **Test end-to-end** - Full user flow

## Environment Variables

Update `.env`:
```bash
# Database
DATABASE_URL=postgresql://localhost/strategyevolve

# JWT
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 days

# Existing
FASTINO_API_KEY=...
LINKUP_API_KEY=...
```

## Testing Checklist

- [ ] User can register
- [ ] User can login
- [ ] JWT token is returned
- [ ] Protected endpoints require auth
- [ ] Invalid token returns 401
- [ ] User can only see their own strategies
- [ ] User can only see their own trades
- [ ] Trades are saved to database
- [ ] Strategies are saved to database
- [ ] Evolution works with database
- [ ] Fastino uses user-specific ID
- [ ] Database persists after restart

## Benefits

✅ **Data Persistence** - No data loss on restart
✅ **Multi-User Support** - Each user has isolated data
✅ **Secure Authentication** - Industry-standard JWT
✅ **Scalable** - PostgreSQL can handle production load
✅ **Production Ready** - Proper database architecture
✅ **Audit Trail** - All trades and strategies logged

## Next Steps

Ready to implement? Let me know if you want to:
1. Start with PostgreSQL setup
2. Create database models
3. Implement authentication
4. Update frontend

Or proceed with full implementation?
