# Development Setup Guide

This guide will help you set up the pretix ticketing platform for local development.

## Prerequisites

- **Python 3.10+** (check with `python --version`)
- **pip** (Python package manager)
- **Git** (version control)
- **SQLite** (included with Python, used for development)

### Optional (for production-like setup)
- PostgreSQL 12+
- Redis 6+
- Node.js (for frontend asset compilation)

---

## Quick Setup (Development)

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/pretix-master.git
cd pretix-master
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install pretix and development dependencies
pip install -e ".[dev]"
```

### 4. Set Up Database

```bash
cd src

# Run migrations to create database tables
python manage.py migrate

# Seed demo data (creates sample events, items, orders)
python manage.py seed_demo_data
```

### 5. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### 6. Run Development Server

```bash
python manage.py runserver
```

The application will be available at: **http://localhost:8000/**

---

## Demo Login Credentials

| Field | Value |
|-------|-------|
| Email | admin@pretix.demo |
| Password | Demo@Admin123 |

---

## Demo Events

After seeding, these demo events will be available:

| Event | URL | Description |
|-------|-----|-------------|
| TechConf 2025 | /techevents/techconf2025/ | Tech conference with workshops |
| Summer Beats Festival | /soundwave/summerbeats2025/ | Music festival |
| Python Workshop Series | /techevents/python-mastery/ | Workshop series with subevents |

---

## Management Commands

### Seed Demo Data
```bash
python manage.py seed_demo_data

# To clear and re-seed:
python manage.py seed_demo_data --clear
```

### Run Tests
```bash
pytest tests/

# With coverage:
pytest --cov=pretix tests/
```

### Create Superuser
```bash
python manage.py createsuperuser
```

### Compile Translations
```bash
python manage.py compilemessages
```

### Rebuild Static Assets
```bash
python manage.py rebuild
```

---

## Project URLs

| URL | Description |
|-----|-------------|
| / | Landing page |
| /control/ | Admin dashboard (login required) |
| /control/events/ | Event management |
| /control/organizers/ | Organizer settings |
| /{organizer}/{event}/ | Public ticket shop |
| /api/v1/ | REST API root |

---

## Configuration

Pretix looks for configuration in these locations (in order):
1. `/etc/pretix/pretix.cfg`
2. `~/.pretix.cfg`
3. `./pretix.cfg` (current directory)
4. `PRETIX_CONFIG_FILE` environment variable

### Minimal Development Config

Create `src/pretix.cfg`:

```ini
[pretix]
instance_name=My Pretix Dev
url=http://localhost:8000
currency=USD

[database]
backend=sqlite3

[locale]
default=en
timezone=America/New_York
```

---

## Troubleshooting

### "No module named 'pretix'"
Make sure you've activated the virtual environment and installed the package:
```bash
source venv/bin/activate
pip install -e ".[dev]"
```

### Database errors after pulling updates
Run migrations:
```bash
python manage.py migrate
```

### Static files not loading
Collect static files:
```bash
python manage.py collectstatic --noinput
```

### Permission denied errors
Check file permissions on the data directory:
```bash
chmod -R 755 src/data/
```

---

## Running Tests

```bash
# Run all tests
cd src
pytest tests/

# Run specific test file
pytest tests/api/test_events.py

# Run with verbose output
pytest -v tests/

# Run with coverage report
pytest --cov=pretix --cov-report=html tests/
```

---

## API Documentation

The REST API is available at `/api/v1/`. Key endpoints:

| Endpoint | Description |
|----------|-------------|
| `/api/v1/organizers/` | List organizers |
| `/api/v1/organizers/{slug}/events/` | List events |
| `/api/v1/organizers/{slug}/events/{slug}/items/` | List items |
| `/api/v1/organizers/{slug}/events/{slug}/orders/` | List orders |

### Authentication

Generate an API token in the admin panel:
1. Go to `/control/`
2. Navigate to your team settings
3. Create an API token

Use the token in requests:
```bash
curl -H "Authorization: Token YOUR_TOKEN" http://localhost:8000/api/v1/organizers/
```

---

## Additional Resources

- [Official Documentation](https://docs.pretix.eu/)
- [API Reference](https://docs.pretix.eu/api/)
- [Plugin Development](https://docs.pretix.eu/dev/development/plugins/)
