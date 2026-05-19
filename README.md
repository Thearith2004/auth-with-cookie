# Python Cookie - FastAPI Authentication Project

A modern, production-ready FastAPI application with **cookie-based session authentication**, clean architecture, and best practices.

## Features

✅ Cookie-based session authentication (no JWT)
✅ Password hashing with bcrypt
✅ Signed session tokens with itsdangerous
✅ Admin user seeding
✅ Protected routes with dependencies
✅ Clean separation of concerns
✅ Type hints throughout
✅ CORS enabled
✅ SQLAlchemy ORM
✅ SQLite database (ready for PostgreSQL)

## Quick Start

### 1. Setup Environment
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Create Admin User
```bash
python seed.py
```

**Default Admin Credentials:**
- Email: `admin@gmail.com`
- Password: `Password123!`

### 3. Run Application
```bash
uvicorn app.main:app --reload
```

Visit:
- 🌐 API: `http://localhost:8000`
- 📚 Docs: `http://localhost:8000/docs`
- 🔄 Alternative Docs: `http://localhost:8000/redoc`

## Project Structure

```
app/
├── main.py                      # FastAPI app entry point
├── config.py                    # Settings from environment
├── database.py                  # SQLAlchemy setup
│
├── models/                      # Database models
│   └── user.py
│
├── schemas/                     # Request/Response schemas
│   └── user.py
│
├── controllers/                 # Business logic
│   └── auth_controller.py
│
├── routes/                      # API endpoints
│   └── auth.py
│
└── utils/                       # Helper utilities
    ├── security.py             # Hashing & session management
    └── dependencies.py         # Auth dependencies

tests/                          # Test suite
seed.py                         # Database seeder
requirements.txt                # Dependencies
.env                            # Environment variables
.env.example                    # Environment template
AUTH_GUIDE.md                   # Complete authentication guide
```

## Authentication Flow

1. **Register/Login** → Send credentials
2. **Validate** → Check email & password
3. **Create Session** → Generate signed token
4. **Set Cookie** → HTTP-only, Secure cookie
5. **Protected Routes** → Validate cookie on each request

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/auth/register` | Register new user |
| `POST` | `/api/auth/login` | Login & get session cookie |
| `GET` | `/api/auth/me` | Get current user (protected) |
| `POST` | `/api/auth/logout` | Logout & clear cookie |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Welcome message |
| `GET` | `/health` | Health check |

## Usage Examples

### Register User
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123!",
    "full_name": "John Doe"
  }'
```

### Login (Get Session Cookie)
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@gmail.com",
    "password": "Password123!"
  }' \
  -c cookies.txt
```

### Get Current User (Protected)
```bash
curl http://localhost:8000/api/auth/me \
  -b cookies.txt
```

## Creating Protected Routes

```python
from fastapi import Depends
from app.utils import get_current_user, get_current_admin

# Require authentication
@app.get("/protected")
def protected_route(current_user = Depends(get_current_user)):
    return {"user": current_user.email}

# Require admin privileges
@app.delete("/admin-only")
def admin_route(current_user = Depends(get_current_admin)):
    return {"message": "Admin action"}
```

## Environment Configuration

Create `.env` file from `.env.example`:

```env
# Security
SECRET_KEY=change-this-in-production
SESSION_SECRET_KEY=change-this-in-production

# Database
DATABASE_URL=sqlite:///./test.db

# Session Settings
SESSION_COOKIE_MAX_AGE=86400  # 24 hours
SESSION_COOKIE_SECURE=False   # Set True for HTTPS
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=lax
```

## Database

- **Default:** SQLite (`test.db`)
- **Production:** PostgreSQL, MySQL supported

Change database in `.env`:
```env
# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost/dbname

# MySQL
DATABASE_URL=mysql+pymysql://user:password@localhost/dbname
```

## Security Notes

⚠️ **Before Production:**
1. Change `SECRET_KEY` and `SESSION_SECRET_KEY` in `.env`
2. Set `SESSION_COOKIE_SECURE=True` (requires HTTPS)
3. Use PostgreSQL or MySQL instead of SQLite
4. Enable HTTPS
5. Run tests

## Testing

### Manual Testing
```bash
# Run app
uvicorn app.main:app --reload

# In another terminal
python -m pytest
```

### API Testing (FastAPI Docs)
Visit: `http://localhost:8000/docs`

## Standards & Best Practices

✅ **Code Quality**
- Type hints on all functions
- Comprehensive error handling
- Pydantic validation
- Clean code architecture

✅ **Security**
- Password hashing (bcrypt)
- Signed session tokens
- HTTP-only cookies
- CORS configured
- Input validation

✅ **Maintainability**
- Clear folder structure
- Separation of concerns
- Reusable dependencies
- Comprehensive documentation

## Troubleshooting

**Session expired?**
- Login again, default expiry is 24 hours

**Cookie not working?**
- Enable cookies in browser
- Check CORS settings
- Use `credentials: 'include'` in fetch

**Admin user not found?**
- Run `python seed.py` again

## Next Steps

1. Read [AUTH_GUIDE.md](AUTH_GUIDE.md) for detailed authentication guide
2. Add more routes in `app/routes/`
3. Customize user model in `app/models/user.py`
4. Add validation rules in `app/schemas/`
5. Implement business logic in controllers

## Resources

- 📖 [FastAPI Docs](https://fastapi.tiangolo.com/)
- 🔐 [Passlib Docs](https://passlib.readthedocs.io/)
- 🍪 [itsdangerous Docs](https://itsdangerous.palletsprojects.com/)
- 🗄️ [SQLAlchemy Docs](https://www.sqlalchemy.org/)

## License

MIT License - Feel free to use this template for your projects!

