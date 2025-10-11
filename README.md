# Finventory - Finance & Inventory Management System

**Developer:** Abdulaziz Alqudimi  
**Company:** Alqudimi Technology  
**Contact:** eng7mi@gmail.com  
**Repository:** [https://github.com/Alqudimi/Finventory](https://github.com/Alqudimi/Finventory)

![License](https://img.shields.io/badge/license-Proprietary-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.118+-green.svg)

## 📋 Overview

Finventory is a production-ready, full-stack Finance and Inventory Management System designed to provide comprehensive financial tracking, inventory control, and business analytics. Built with a FastAPI backend and a modern JavaScript frontend, it delivers a robust, scalable, and user-friendly solution for managing complex business operations.

The system incorporates advanced features such as **AI-powered insights**, multi-currency support, detailed tax management, recurring invoicing, multi-warehouse inventory, and extensive reporting capabilities, positioning it as a powerful tool for businesses seeking to streamline their finance and inventory processes.

## ✨ Key Features

### 🔐 Authentication & Security
- JWT token-based authentication
- Role-based access control (Admin, Accountant, Inventory Manager)
- Bcrypt password hashing
- Secure session management

### 🤖 AI-Powered Features
Powered by Google Gemini 2.5 AI:
- **AI Transaction Categorization**: Automatically categorizes financial transactions with confidence scores
- **Smart Product Description Generator**: Creates professional product descriptions
- **AI Financial Insights**: Comprehensive business analysis with recommendations
- **AI Business Assistant**: Interactive chat interface for business queries
- **Intelligent Invoice Summaries**: Generates professional invoice summaries

### 💰 Accounting Module
- Income/expense tracking
- Customer/supplier management
- Invoice generation and management
- Transaction history
- Payment tracking
- Tax management
- Recurring invoices
- Multi-currency support
- Bank reconciliation
- Budget management

### 📦 Inventory Module
- Product CRUD operations
- Real-time stock tracking
- Low-stock alerts
- Purchase order management
- Automatic inventory updates
- Fixed asset tracking
- Multi-warehouse management
- Barcode/QR code generation

### 📊 Reports & Analytics
- Extensive reporting capabilities
- CSV/PDF exports
- Sales forecasting
- Profit margins analysis
- Trend analysis
- Advanced analytics dashboards

### 🏢 Enterprise Features
- Comprehensive audit trails
- Batch import/export
- Email notifications
- Professional UI/UX

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- PostgreSQL database
- Google Gemini API key (for AI features)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Alqudimi/Finventory.git
cd Finventory
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env file with your configuration
```

4. **Set up the database**
```bash
# Create PostgreSQL database
createdb finventory

# Update DATABASE_URL in .env file
DATABASE_URL=postgresql://postgres:password@localhost/finventory
```

5. **Run the application**
```bash
python run.py
```

The application will be available at `http://localhost:5000`

### Default Test Credentials

- **Admin**: `admin` / `admin`
- **Accountant**: `accountant` / `accountant`
- **Inventory Manager**: `inventory` / `inventory`

## 🏗️ Architecture

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM for PostgreSQL interactions
- **Pydantic**: Data validation
- **python-jose**: JWT token handling
- **ReportLab**: PDF generation
- **Uvicorn**: ASGI server

### Frontend
- **Vanilla JavaScript**: Modular architecture
- **HTML5 & CSS3**: Modern web standards
- **Font Awesome**: Icon library
- **Chart.js**: Interactive data visualizations
- **LocalStorage**: Client-side session management

### Database
- **PostgreSQL**: Primary database
- Optimized queries with indexing
- Support for complex relationships

## 📁 Project Structure

```
Finventory/
├── backend/
│   ├── models/          # Database models
│   ├── routes/          # API endpoints
│   ├── services/        # Business logic
│   ├── utils/           # Utility functions
│   ├── main.py          # Application entry point
│   └── seed_data.py     # Database seeding
├── frontend/
│   ├── static/
│   │   ├── css/         # Stylesheets
│   │   └── js/          # JavaScript modules
│   └── templates/       # HTML pages
├── tests/               # Test suite
├── doc/                 # Arabic documentation
├── run.py               # Application launcher
├── requirements.txt     # Python dependencies
└── .env.example         # Environment variables template
```

## 🧪 Testing

The project includes a comprehensive test suite with 195+ test cases covering:
- All API route modules
- Database models
- Utility functions
- Role-based authorization
- Validation and error handling

Run tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=backend --cov-report=html
```

## 📚 Documentation

Complete Arabic documentation is available in the `doc/` folder:
- Installation Guide
- User Manual
- API Documentation
- Features Guide
- Troubleshooting Guide
- Developer Guide

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:password@localhost/finventory` |
| `SESSION_SECRET` | JWT secret key | `your-secret-key-change-in-production` |
| `GEMINI_API_KEY` | Google Gemini API key | Required for AI features |
| `SMTP_HOST` | SMTP server host | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP server port | `587` |
| `SMTP_USER` | SMTP username | - |
| `SMTP_PASSWORD` | SMTP password | - |
| `FROM_EMAIL` | Sender email address | `noreply@finventory.com` |
| `FROM_NAME` | Sender name | `Finventory` |

## 🛡️ Security

- All passwords are hashed using bcrypt
- JWT tokens for secure authentication
- Role-based access control
- SQL injection protection via SQLAlchemy ORM
- XSS protection
- CSRF protection

## 📈 API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:5000/docs`
- ReDoc: `http://localhost:5000/redoc`

## 🤝 Support

For support, bug reports, or feature requests:
- **Email**: eng7mi@gmail.com
- **Repository**: [https://github.com/Alqudimi/Finventory](https://github.com/Alqudimi/Finventory)

## 👨‍💻 Developer

**Abdulaziz Alqudimi**

## 📄 License

Copyright © 2025 Alqudimi Technology. All rights reserved.

This software is proprietary and confidential. Unauthorized copying, distribution, or use of this software, via any medium, is strictly prohibited.

---

Made with ❤️ by Alqudimi Technology
