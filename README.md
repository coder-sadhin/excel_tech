     
# Excel Tech - E-commerce Platform

## Overview
Excel Tech is a comprehensive Django-based e-commerce platform specializing in gadgets and electronics. The platform serves as Bangladesh's top gadget shop, offering a wide range of products from smartphones to accessories with a complete online shopping experience.

## 🚀 Features

### Core Functionality
- **Product Management**: Comprehensive device catalog with detailed specifications
- **User Authentication**: Custom user system with email-based login
- **Shopping Cart**: Advanced cart management with variant support
- **Order Management**: Complete order processing and tracking system
- **Digital Wallet**: Integrated wallet system for payments and transactions
- **User Dashboard**: Personalized user experience with order history and account management
- **Admin Panel**: Enhanced Django admin with Jazzmin theme

### Product Categories
- **Devices**: Smartphones, tablets, and electronic devices with detailed specifications
- **Accessories**: Device accessories with compatibility tracking
- **Variants**: Multiple configurations (RAM, Storage, Colors) for each device

## 🛠️ Technology Stack

### Backend
- **Framework**: Django 4.2.20
- **Database**: PostgreSQL (psycopg2-binary)
- **Authentication**: Custom email-based authentication system
- **Admin Interface**: Django Jazzmin for enhanced admin experience

### Frontend
- **Styling**: Tailwind CSS
- **Templates**: Django template system with responsive design
- **JavaScript**: Alpine.js for interactive components

### Development Tools
- **Code Formatting**: Black
- **Extensions**: Django Extensions
- **Environment Management**: python-decouple, python-dotenv
- **Image Processing**: Pillow

## 📁 Project Structure

```
Excel_tech/
├── Excel_tech/          # Main project configuration
│   ├── settings.py      # Django settings
│   ├── urls.py          # URL routing
│   ├── logging.py       # Logging configuration
│   └── wsgi.py          # WSGI application
├── Core/                # Core functionality and homepage
├── accounts/            # Custom user authentication
├── products/            # Device and product management
├── Accessories/         # Accessory management
├── Cart/                # Shopping cart functionality
├── Order/               # Order processing and management
├── Wallet/              # Digital wallet system
├── UserDashBoard/       # User dashboard and profile
├── staticfiles/         # Static files
├── examples/            # Configuration examples
└── requirements.txt     # Python dependencies
```

## 🗄️ Database Models

### Core Models
- **Device**: Main product model with specifications
- **DeviceVariant**: RAM/Storage configurations
- **DeviceImage**: Product images
- **ColorStock**: Inventory management by color
- **Accessorise**: Accessory products

### E-commerce Models
- **Cart/CartItem**: Shopping cart management
- **Order/OrderItem**: Order processing
- **Wallet/WalletTransaction**: Digital wallet system
- **CustomUser**: Enhanced user model

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.8+
- PostgreSQL
- Node.js (for Tailwind CSS)

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Excel_tech
   ```

2. **Create virtual environment**
   ```bash
   python -m venv myenv
   myenv\Scripts\activate  # Windows
   # source myenv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**
   - Copy `examples/local_settings.example` to `Excel_tech/local_settings.py`
   - Configure database settings, secret key, and other environment variables

5. **Database Setup**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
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

## 🔧 Configuration

### Environment Variables
Create `Excel_tech/local_settings.py` with:
```python
SECRET_KEY = 'your-secret-key'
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

# Email configuration
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = 'your-email@gmail.com'

# Directory paths
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
STATICFILES_DIR = os.path.join(BASE_DIR, 'static')
STATIC_DIR = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_DIR = os.path.join(BASE_DIR, 'media')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')
```

## 🚀 Deployment

Example configuration files are provided in the `examples/` directory:
- `nginx.example`: Nginx configuration
- `uwsgi.example`: uWSGI configuration
- `service.example`: Systemd service file

## 📧 Contact Information

- **Phone**: 0123-456-789
- **Email**: support@exceltech.com
- **Address**: 123 Excel Tech Street, Dhaka, Bangladesh

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and ensure code quality
5. Submit a pull request

## 📄 License

This project is proprietary software for Excel Tech Bangladesh.

---

**Excel Tech** - Your trusted partner for gadgets and electronics in Bangladesh.


        