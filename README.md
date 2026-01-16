# Pretix - Event Ticketing Platform

A event ticketing and registration platform built with Django. This project demonstrate Django development with complex business logic, payment integrations, and multi-tenant architecture.

---

## Tech Stack

| Category | Technologies |
|----------|-------------|
| **Backend** | Python 3.10+, Django 4.2, Django REST Framework |
| **Database** | PostgreSQL (production), SQLite (development) |
| **Caching** | Redis, Memcached |
| **Task Queue** | Celery with Redis/RabbitMQ |
| **Frontend** | Bootstrap 3, jQuery, Vue.js components |
| **PDF Generation** | ReportLab |
| **Payments** | Stripe, PayPal, Bank Transfer |
| **Authentication** | Django Auth, OAuth2, WebAuthn/2FA |
| **API** | RESTful JSON API with comprehensive documentation |

---

## Features

### Core Functionality
- Multi-tenant architecture with organizer isolation
- Event creation with flexible date/time handling
- Product/ticket management with variations and quotas
- Shopping cart with reservation system
- Multiple payment gateway integrations

### Advanced Features
- Sub-events for recurring events/workshops
- Waiting list management
- Voucher/discount code system
- Check-in management with mobile app support
- PDF ticket generation with QR codes
- Comprehensive reporting and statistics

### Technical Highlights
- RESTful API with OAuth2 authentication
- Webhook support for third-party integrations
- Multi-language support (59+ languages)
- Audit logging for compliance
- Background task processing with Celery
- Comprehensive test suite with pytest

---

## Quick Start

### Prerequisites
- Python 3.10 or higher
- pip and virtualenv
- Redis (optional, for caching)

### Installation

```bash
# Clone the repository
git clone https://github.com/wariok_gm/pretix-master.git
cd pretix-master

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Navigate to source directory
cd src

# Run database migrations
python manage.py migrate

# Seed demo data (creates sample events, items, orders)
python manage.py seed_demo_data

# Create static files
python manage.py collectstatic --noinput

# Start development server
python manage.py runserver
```

### Access the Application

| URL | Description |
|-----|-------------|
| http://localhost:8000/ | Landing page |
| http://localhost:8000/control/ | Admin dashboard |
| http://localhost:8000/techevents/techconf2025/ | Demo tech conference |
| http://localhost:8000/soundwave/summerbeats2025/ | Demo music festival |

### Demo Credentials
- **Email:** admin@pretix.demo
- **Password:** Demo@Admin123

---

## Project Structure

```
pretix-master/
├── src/
│   ├── pretix/
│   │   ├── base/           # Core models, business logic
│   │   ├── control/        # Admin/organizer interface
│   │   ├── presale/        # Public ticket shop
│   │   ├── api/            # REST API endpoints
│   │   ├── plugins/        # Payment & feature plugins
│   │   ├── static/         # CSS, JS, images
│   │   └── locale/         # Translations (59+ languages)
│   └── tests/              # Comprehensive test suite
├── doc/                    # Sphinx documentation
└── deployment/             # Production configs
```

---

## Architecture

### Multi-Tenant Design
```
Organizer
  └── Event
        ├── Items (tickets, merchandise)
        │     └── Variations (sizes, dates)
        ├── Quotas (inventory management)
        ├── Orders
        │     ├── OrderPositions
        │     └── Payments/Refunds
        └── Check-in Lists
```

### Key Design Patterns
- **Repository Pattern**: Clean data access layer
- **Service Layer**: Business logic separation
- **Plugin Architecture**: Extensible payment/output providers
- **Scoped Queries**: django-scopes for tenant isolation
- **Signal Dispatching**: Loose coupling via Django signals

---

## API Examples

Authentication
Pretix uses token-based authentication for its REST API.
API tokens can be created by authenticated users via the control panel.

Create an API token
  1.  Log in to /control/
  2.  Navigate to Global settings → API tokens
  3.  Create a token with the required scopes
  4.  Use the token in API requests as shown below

### List Events
```bash
curl -X GET "http://localhost:8000/api/v1/organizers/techevents/events/" \
  -H "Authorization: Token YOUR_API_TOKEN"
```

### Create Order
```bash
curl -X POST "http://localhost:8000/api/v1/organizers/techevents/events/techconf2025/orders/" \
  -H "Authorization: Token YOUR_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "customer@example.com",
    "positions": [{"item": 1, "price": "299.00"}]
  }'
```

---

## Testing

```bash
# Run full test suite
cd src
pytest tests/

# Run with coverage
pytest --cov=pretix tests/

# Run specific test modules
pytest tests/api/           # API tests
pytest tests/control/       # Admin interface tests
pytest tests/presale/       # Shop interface tests
```

---

## Key Skills

- **Enterprise Django Development** - Complex ORM queries, custom managers, migrations
- **Multi-tenant SaaS Architecture** - Tenant isolation, scoped queries
- **Payment Gateway Integration** - Stripe, PayPal, webhook handling
- **RESTful API Design** - DRF serializers, authentication, pagination
- **Background Task Processing** - Celery workers, task scheduling
- **Internationalization** - 59+ language support, currency handling
- **Security Best Practices** - CSRF, XSS prevention, audit logging

---

## License

This project is licensed under the GNU AGPL v3 with additional terms. See [LICENSE](LICENSE) for details.
