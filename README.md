<div align="center">

# 📱 Excel Tech

**Bangladesh's Premier Gadget & Electronics E-commerce Platform**

[![Django](https://img.shields.io/badge/Django-4.2.20-green.svg?style=for-the-badge&logo=django)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg?style=for-the-badge&logo=python)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-blue.svg?style=for-the-badge&logo=postgresql)](https://www.postgresql.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.x-38B2AC.svg?style=for-the-badge&logo=tailwind-css)](https://tailwindcss.com/)
[![License](https://img.shields.io/badge/License-Proprietary-red.svg?style=for-the-badge)](LICENSE)

[Features](#-features) • [Demo](#-demo) • [Installation](#-installation--setup) • [Documentation](#-documentation) • [Contributing](#-contributing)

</div>

---

## 📖 Overview

Excel Tech is a comprehensive, production-ready Django-based e-commerce platform specializing in gadgets and electronics. Built with modern web technologies and best practices, it provides a complete online shopping experience with advanced features like variant management, digital wallet integration, and real-time order tracking.

### 🎯 Key Highlights

- **🏢 Enterprise-Grade Architecture**: Modular app structure with clean separation of concerns
- **🔐 Secure Authentication**: Custom email-based authentication with django-allauth integration
- **💳 Digital Wallet**: Built-in wallet system with transaction history and top-up functionality
- **📦 Advanced Inventory**: Color-wise stock management with variant support (RAM/Storage)
- **🛒 Smart Cart**: Coupon system, delivery charge calculation, and conflict resolution
- **📊 Revenue Tracking**: Comprehensive profit tracking and sales analytics
- **🎨 Modern UI**: Tailwind CSS with Alpine.js for interactive components

---

## ✨ Features

### 🛍️ E-commerce Core

| Feature | Description |
|---------|-------------|
| **Product Catalog** | Comprehensive device catalog with detailed specifications, variants, and images |
| **Variant Management** | Multiple configurations (RAM, Storage, Colors) with individual pricing |
| **Smart Search** | Filter by brand, category, price range, and availability |
| **Featured Products** | Highlighted products with tag-based categorization |
| **Related Products** | Intelligent product recommendations |

### 👤 User Management

| Feature | Description |
|---------|-------------|
| **Custom Authentication** | Email-based login system with phone number support |
| **User Dashboard** | Personalized experience with order history and profile management |
| **Address Management** | Multiple delivery addresses with inside/outside Dhaka categorization |
| **Password Reset** | Secure password recovery via email |

### 🛒 Shopping Experience

| Feature | Description |
|---------|-------------|
| **Advanced Cart** | Add/remove items, quantity management, variant selection |
| **Coupon System** | Percentage and fixed-amount discounts with validity periods |
| **Delivery Calculation** | Automatic delivery charge based on location |
| **Conflict Resolution** | Modal-based handling for out-of-stock scenarios |
| **Pre-order Support** | Pre-order functionality for upcoming products |

### 💳 Payment & Wallet

| Feature | Description |
|---------|-------------|
| **Digital Wallet** | In-app wallet with balance management |
| **Multiple Payment Methods** | bKash, Nagad, Rocket, Bank Transfer, Wallet |
| **Payment Verification** | Admin verification for manual payments |
| **Transaction History** | Complete audit trail of all transactions |

### 📦 Order Management

| Feature | Description |
|---------|-------------|
| **Order Tracking** | Real-time order status with tracking codes |
| **Status Workflow** | Comprehensive status management (Pending → Delivered) |
| **Delivery Types** | COD, Pre-order, Prepaid, In-store Cash |
| **Order History** | Historical order data with django-simple-history |
| **Email Notifications** | Automated email confirmations for orders |

### 📊 Admin & Analytics

| Feature | Description |
|---------|-------------|
| **Enhanced Admin** | Django Jazzmin with modern dashboard |
| **Revenue Tracking** | Monthly revenue reports with profit calculations |
| **Stock Management** | Color-wise inventory with low-stock alerts |
| **Order Analytics** | Sales performance and order statistics |
| **Content Management** | Banner carousel, blog management (CKEditor 5) |

---

## 🛠️ Technology Stack

### Backend Technologies

```
┌─────────────────────────────────────────────────────────────┐
│  Django 4.2.20          │  Core Web Framework               │
│  PostgreSQL             │  Primary Database                 │
│  django-allauth         │  Authentication System            │
│  django-jazzmin         │  Admin Interface                  │
│  django-ckeditor-5      │  Rich Text Editor                 │
│  django-simple-history  │  Model History Tracking           │
│  django-ratelimit       │  Rate Limiting Protection         │
│  django-extensions      │  Development Utilities            │
└─────────────────────────────────────────────────────────────┘
```

### Frontend Technologies

```
┌─────────────────────────────────────────────────────────────┐
│  Tailwind CSS           │  Utility-First CSS Framework      │
│  Alpine.js              │  Lightweight JavaScript Framework │
│  Django Templates       │  Server-Side Rendering            │
└─────────────────────────────────────────────────────────────┘
```

### Development Tools

| Tool | Purpose |
|------|---------|
| **Black** | Code formatting |
| **Pillow** | Image processing |
| **python-decouple** | Environment variable management |
| **python-dotenv** | .env file support |

---

## 📁 Project Structure

```
Excel_tech/
├── 📂 Excel_tech/              # Main project configuration
│   ├── settings.py             # Django settings
│   ├── urls.py                 # Root URL routing
│   ├── logging.py              # Logging configuration
│   ├── middleware.py           # Custom middleware
│   └── wsgi.py                 # WSGI application
│
├── 📂 Core/                    # Core functionality
│   ├── models.py               # Category, Brand, Coupon models
│   ├── views.py                # Homepage, product listings
│   └── templates/              # Base templates, partials
│
├── 📂 accounts/                # User authentication
│   ├── models.py               # CustomUser model
│   ├── backends.py             # Email authentication backend
│   └── templates/              # Login, register, password reset
│
├── 📂 products/                # Device management
│   ├── models.py               # Device, DeviceVariant, ColorStock
│   └── templates/              # Product detail pages
│
├── 📂 Accessories/             # Accessory management
│   ├── models.py               # Accessorise, AccessoryColorStock
│   └── templates/              # Accessory pages
│
├── 📂 Cart/                    # Shopping cart
│   ├── models.py               # Cart, CartItem models
│   └── views.py                # Cart operations
│
├── 📂 Order/                   # Order processing
│   ├── models.py               # Order, OrderItem models
│   ├── signals.py              # Order signals
│   └── management/             # Custom management commands
│
├── 📂 Wallet/                  # Digital wallet
│   ├── models.py               # Wallet, WalletTransaction
│   └── signals.py              # Wallet signals
│
├── 📂 UserDashBoard/           # User dashboard
│   ├── views.py                # Profile, orders, wallet views
│   └── templates/              # Dashboard templates
│
├── 📂 Banner/                  # Banner management
│   └── models.py               # BannerCarousel, BannerImage
│
├── 📂 Blogs/                   # Blog section
│   └── templates/              # Blog templates
│
├── 📂 Outlets/                 # Outlet modal management
│   └── models.py               # OutletModalImage
│
├── 📂 Revenue/                 # Revenue tracking
│   ├── models.py               # Revenue, RevenueRecord
│   └── signals.py              # Revenue calculation signals
│
├── 📂 examples/                # Configuration examples
│   ├── local_settings.example  # Local settings template
│   ├── nginx.example           # Nginx configuration
│   ├── uwsgi.example           # uWSGI configuration
│   └── service.example         # Systemd service file
│
├── 📂 staticfiles/             # Collected static files
│   ├── favicon/                # Favicon assets
│   └── images/                 # Static images
│
├── 📄 manage.py                # Django management script
├── 📄 requirements.txt         # Python dependencies
├── 📄 tailwind.config.js       # Tailwind configuration
├── 📄 postcss.config.js        # PostCSS configuration
└── 📄 README.md                # Project documentation
```

---

## 🗄️ Database Models

### Core Models

#### Device & Variants

```python
Device                    # Main product model
├── device_ref           # Unique reference (etl-YY-XXXXXX)
├── brand                # Brand name
├── model_name           # Product model
├── device_type          # Category foreign key
├── is_featured          # Featured product flag
├── tags                 # Comma-separated tags
├── available            # Availability status
└── description          # Product description

DeviceVariant            # RAM/Storage configurations
├── device               # Device foreign key
├── ram                  # RAM configuration
├── storage              # Storage configuration
├── price                # Base price
└── profit_margin_variant # Profit margin

ColorStock               # Color-wise inventory
├── variant              # DeviceVariant foreign key
├── name                 # Color name
├── image_url            # Color image
└── stock                # Available quantity
```

#### Accessory Models

```python
Accessorise              # Accessory products
├── device_ref           # Unique reference (etl-a-YY-XXXXXX)
├── name                 # Product name
├── brand                # Brand name
├── discount             # Discount amount
└── tags                 # Search tags

AccessoryColorStock      # Accessory inventory
├── accessory            # Accessorise foreign key
├── price                # Base price
├── profit_margin        # Profit margin
└── stock                # Available quantity
```

### E-commerce Models

#### Cart System

```python
Cart                     # Shopping cart
├── user                 # User foreign key
├── coupon               # Applied coupon
├── discount             # Discount amount
├── delivery_location    # Inside/outside Dhaka
├── delivery_charge      # Calculated delivery cost
├── total_price          # Final price
└── total_cost           # Original price

CartItem                 # Cart items
├── cart                 # Cart foreign key
├── product              # Generic foreign key (Device/Accessorise)
├── variant              # DeviceVariant foreign key
├── quantity             # Item quantity
├── unit_price           # Price per unit
└── is_preorder          # Pre-order flag
```

#### Order System

```python
Order                    # Customer orders
├── order_id             # Unique order ID
├── user                 # User foreign key
├── delivery_type        # COD/Pre-order/Prepaid/InStore
├── payment_method       # Wallet/Mobile Banking/Bank Transfer
├── payment_status       # Pending/Verified/Rejected
├── order_status         # Order workflow status
├── tracking_code        # Shipment tracking
├── consignment_id       # Courier consignment
└── delivery_address     # Shipping address

OrderItem                # Order line items
├── order                # Order foreign key
├── product_name         # Product name
├── variant              # Variant details
├── quantity             # Quantity ordered
├── price                # Unit price
└── color                # Selected color
```

### Wallet System

```python
Wallet                   # User wallet
├── user                 # User foreign key
└── balance              # Current balance

WalletTransaction        # Transaction history
├── wallet               # Wallet foreign key
├── amount               # Transaction amount
├── transaction_type     # Deposit/Withdrawal/Refund
├── status               # Pending/Approved/Rejected
└── receipt_image        # Payment receipt
```

### Order Status Workflow

```
┌─────────────┐    ┌────────────┐    ┌─────────────┐
│   Pending   │───▶│ Confirmed  │───▶│ Processing  │
└─────────────┘    └────────────┘    └─────────────┘
                                            │
                                            ▼
┌─────────────────┐    ┌───────────────────────┐
│    Shipped      │◀───│ Waiting for Shipment  │
└─────────────────┘    └───────────────────────┘
        │
        ▼
┌─────────────────┐    ┌───────────────────────┐
│ Out for Delivery│───▶│      Delivered        │
└─────────────────┘    └───────────────────────┘

Alternative Paths:
┌─────────────┐              ┌─────────────┐
│  Cancelled  │◀────────────│   Pending   │
└─────────────┘              └─────────────┘
```

---

## ⚙️ Installation & Setup

### Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.8+ | Runtime environment |
| PostgreSQL | 13+ | Database |
| Node.js | 16+ | Tailwind CSS compilation |
| pip | Latest | Package management |

### 🚀 Quick Start

1. **Clone the Repository**
   ```bash
   git clone <repository-url>
   cd Excel_tech
   ```

2. **Create Virtual Environment**
   ```bash
   # Windows
   python -m venv myenv
   myenv\Scripts\activate

   # Linux/Mac
   python -m venv myenv
   source myenv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment**
   ```bash
   # Copy example configuration
   copy examples\local_settings.example Excel_tech\local_settings.py

   # Edit the file with your settings
   ```

5. **Database Setup**
   ```bash
   # Create migrations
   python manage.py makemigrations

   # Apply migrations
   python manage.py migrate

   # Create superuser
   python manage.py createsuperuser
   ```

6. **Collect Static Files**
   ```bash
   python manage.py collectstatic
   ```

7. **Run Development Server**
   ```bash
   python manage.py runserver
   ```

8. **Access the Application**
   - Frontend: http://127.0.0.1:8000/
   - Admin Panel: http://127.0.0.1:8000/admin/

---

## 🔧 Configuration

### Environment Variables

Create `Excel_tech/local_settings.py` with the following configuration:

```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'your-secret-key-here'
DEBUG = True
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

DB_CONFIG = {
    'ENGINE': 'django.db.backends.postgresql',
    'NAME': 'excel_tech_db',
    'USER': 'your_db_user',
    'PASSWORD': 'your_db_password',
    'HOST': 'localhost',
    'PORT': '5432',
}

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = 'your-email@gmail.com'

TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
STATICFILES_DIR = os.path.join(BASE_DIR, 'static')
STATIC_DIR = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_DIR = os.path.join(BASE_DIR, 'media')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')
```

### Database Configuration

```python
# PostgreSQL is required for production
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'excel_tech_db'),
        'USER': os.environ.get('DB_USER', 'postgres'),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}
```

---

## 🚀 Deployment

### Production Setup

The `examples/` directory contains production-ready configuration files:

#### Nginx Configuration

```bash
# Copy and edit nginx configuration
sudo cp examples/nginx.example /etc/nginx/sites-available/excel_tech
sudo ln -s /etc/nginx/sites-available/excel_tech /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### uWSGI Configuration

```bash
# Copy uWSGI configuration
cp examples/uwsgi.example /etc/uwsgi/apps-available/excel_tech.ini
ln -s /etc/uwsgi/apps-available/excel_tech.ini /etc/uwsgi/apps-enabled/
```

#### Systemd Service

```bash
# Setup as system service
sudo cp examples/service.example /etc/systemd/system/excel_tech.service
sudo systemctl daemon-reload
sudo systemctl enable excel_tech
sudo systemctl start excel_tech
```

### Production Checklist

- [ ] Set `DEBUG = False`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Set secure `SECRET_KEY`
- [ ] Configure SSL/HTTPS
- [ ] Set up static file serving
- [ ] Configure email backend
- [ ] Set up database backups
- [ ] Configure logging
- [ ] Set up monitoring

---

## 📚 Documentation

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Homepage |
| `/products/` | GET | Product listing |
| `/products/<device_ref>/` | GET | Product detail |
| `/accessories/` | GET | Accessory listing |
| `/cart/` | GET/POST | Shopping cart |
| `/checkout/` | GET/POST | Checkout process |
| `/dashboard/` | GET | User dashboard |
| `/wallet/` | GET | Wallet management |
| `/admin/` | GET | Admin panel |

### Management Commands

```bash
# Update delivery status automatically
python manage.py update_delivery_status

# Collect static files
python manage.py collectstatic

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Database shell
python manage.py dbshell
```

---

## 🔒 Security Features

| Feature | Implementation |
|---------|----------------|
| **CSRF Protection** | Django CSRF middleware |
| **XSS Prevention** | Auto-escaped templates |
| **SQL Injection** | ORM parameterized queries |
| **Rate Limiting** | django-ratelimit |
| **Secure Headers** | Security middleware |
| **Password Hashing** | PBKDF2 with SHA256 |
| **Session Security** | Secure session cookies |

---

## 📊 Performance Optimization

### Database Optimization

- **Indexing**: Strategic indexes on frequently queried fields
- **Select Related**: Optimized foreign key lookups
- **Prefetch Related**: Efficient many-to-many queries
- **Database Connection Pooling**: Configured for production

### Caching Strategy

```python
# Recommended caching setup
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

### Static Files

- **WhiteNoise**: Efficient static file serving
- **CDN Ready**: Configured for CDN integration
- **Compression**: Gzip compression enabled

---

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Run tests for specific app
python manage.py test products
python manage.py test Cart
python manage.py test Order

# Run with coverage
coverage run manage.py test
coverage report
```

---

## 📧 Contact Information

| Contact | Details |
|---------|---------|
| 📞 Phone | 0123-456-789 |
| 📧 Email | support@exceltech.com |
| 📍 Address | 123 Excel Tech Street, Dhaka, Bangladesh |
| 🌐 Website | www.exceltech.com |

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Code Style Guidelines

- Follow PEP 8 style guide
- Use Black for code formatting
- Write docstrings for functions and classes
- Add tests for new features
- Update documentation as needed

### Commit Message Format

```
type(scope): subject

body

footer
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

---

## 📄 License

This project is proprietary software for Excel Tech Bangladesh. All rights reserved.

See [LICENSE](LICENSE) for more information.

---

<div align="center">

**Made with ❤️ in BONGOIT SOLUTIONS**

**Excel Tech** - Your trusted partner for gadgets and electronics

[⬆ Back to Top](#-excel-tech)

</div>
