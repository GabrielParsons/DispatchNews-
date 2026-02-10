# Django News Application

A comprehensive Django-based news application with role-based access control, RESTful API, and content management features.

## 🚀 Features

- **Role-Based Access Control**: Four user roles (Admin, Author, Editor, Reader)
- **Article Management**: Create, edit, approve, and publish articles  
- **Newsletter System**: Curated newsletters with subscriber management
- **RESTful API**: Full API access with JWT authentication
- **Comprehensive Documentation**: Sphinx-generated HTML documentation included

## 📋 Prerequisites

- **Python**: 3.12+ (recommended for security) or 3.9+
- **Database**: MariaDB 12.1+ or MySQL 8.0+
- **Docker** (optional): For containerized deployment

## 🛠️ Setup Instructions

### 📋 Environment Variables Reference

**Before you begin setup**, ensure you have these credentials and configurations ready:

```env
# Django Settings
DEBUG=True
SECRET_KEY=<generate-unique-key>  # Required - see generation command below

# Database Configuration
DB_NAME=news_app_db
DB_USER=news_user
DB_PASSWORD=<strong-password>     # Required - use strong password
DB_HOST=localhost                  # or 'db' for Docker
DB_PORT=3306

# Docker Deployment Only
DB_ROOT_PASSWORD=<strong-password> # Required for Docker setup
```

**How to generate SECRET_KEY:**
```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

**⚠️ Security Requirements:**
- Never commit `.env` file to version control (already in `.gitignore`)
- Use strong, unique passwords for database credentials
- Generate a new SECRET_KEY for each deployment
- For production, use environment variables instead of `.env` file

---

### Option 1: Local Development with venv

1. **Clone and navigate to repository**
   ```bash
   git clone <repository-url>
   cd News_App_Project
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # macOS/Linux
   # OR: venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure database**
   Create MariaDB database and user:
   ```sql
   CREATE DATABASE news_app_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   CREATE USER 'news_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON news_app_db.* TO 'news_user'@'localhost';
   ```

5. **Set environment variables**
   Copy `.env.example` to `.env` and configure:
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials and SECRET_KEY
   ```

   **⚠️ IMPORTANT - Acquiring Secrets:**
   - **SECRET_KEY**: Generate a new one with:
     ```bash
     python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
     ```
   - **DB_PASSWORD**: Use a strong, unique password for your database
   - Never commit `.env` to version control (already in `.gitignore`)
   - For production, use environment variables instead of `.env` file

6. **Run migrations and setup**
   ```bash
   python manage.py migrate
   python manage.py setup_groups
   python manage.py createsuperuser
   ```

7. **Start development server**
   ```bash
   python manage.py runserver
   ```
   Visit http://127.0.0.1:8000

### Option 2: Docker Deployment

1. **Clone repository**
   ```bash
   git clone <repository-url>
   cd News_App_Project
   ```

2. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your values
   ```

   **⚠️ REQUIRED - Set These Secrets:**
   - `SECRET_KEY`: Generate using command above
   - `DB_PASSWORD`: Strong database password
   - `DB_ROOT_PASSWORD`: Strong root password
   - Never commit `.env` file

3. **Build and run**
   ```bash
   docker-compose up --build
   ```

4. **Create superuser** (in another terminal)
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

5. **Access application**
   - Web: http://localhost:8000
   - Database: localhost:3307

## 📚 Documentation

View comprehensive documentation at `docs/build/index.html`:
```bash
open docs/build/index.html  # macOS
```

Documentation includes:
- Installation & usage guides
- Complete API reference
- Database models & relationships
- Permissions & authentication

## 🔐 Security Notes

**⚠️ NEVER commit these to your repository:**
- `.env` file (already in `.gitignore`)
- Database passwords
- SECRET_KEY values
- API tokens or credentials

**For reviewers:** Temporary credentials can be provided separately and should be removed after review.

## 🌐 API Usage

Get JWT token:
```bash
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'
```

Use token in requests:
```bash
curl http://127.0.0.1:8000/api/articles/ \
  -H "Authorization: Bearer <access_token>"
```

## 🐛 Troubleshooting

**Docker port conflict:**
```bash
# Change port in docker-compose.yml
ports:
  - "8001:8000"
```

**Database connection issues:**
```bash
# Check MariaDB is running
docker-compose ps  # Docker
brew services list  # macOS Homebrew
```

---

Built with Django 4.2, Python 3.12, and MariaDB
