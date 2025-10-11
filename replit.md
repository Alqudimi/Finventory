# Finventory - Finance & Inventory Management System

## Overview
Finventory is a production-ready, full-stack Finance and Inventory Management System designed to provide comprehensive financial tracking, inventory control, and business analytics. Built with a FastAPI backend and a modern JavaScript frontend, it aims to deliver a robust, scalable, and user-friendly solution for managing complex business operations. The system incorporates advanced features such as multi-currency support, detailed tax management, recurring invoicing, multi-warehouse inventory, and extensive reporting capabilities, positioning it as a powerful tool for businesses seeking to streamline their finance and inventory processes.

## User Preferences
- **Design Style**: Professional business-focused UI with blue and purple gradients, clean layout
- **Architecture**: Modular, scalable structure with clear separation of concerns
- **Security**: JWT-based authentication, password hashing, role-based access
- **Testing**: Seed data included for immediate testing (admin/admin, accountant/accountant, inventory/inventory)

## Recent Changes (October 2025)
- **Rebranding to Finventory (October 11, 2025)**: Complete rebrand from "Accounting System" to "Finventory" across all templates, pages, and API metadata
- **Comprehensive Help & Support Center (October 11, 2025)**: Created 7 comprehensive help and troubleshooting pages:
  - Help Center (main hub with categories and popular articles)
  - Getting Started Guide (onboarding and initial setup)
  - User Guide (complete feature documentation)
  - Features Overview (capabilities and AI features)
  - FAQ (frequently asked questions)
  - Troubleshooting (common problems and solutions)
  - Common Issues (error messages and quick fixes)
  - All help pages include professional styling, navigation, and are integrated into dashboard footer and user menu
- **Comprehensive Test Suite (October 11, 2025)**: Created complete backend test infrastructure with 31 test files covering 195+ test cases:
  - All 22 API route modules (100% coverage)
  - All 17 database models (100% coverage)  
  - All utility functions (auth, analytics, barcode, audit, AI, email)
  - Comprehensive role-based authorization tests (Admin, Accountant, Inventory Manager)
  - Validation and error handling tests (422, 404, 403, 401 status codes)
  - Deterministic fixtures with SQLite in-memory database
  - Full test documentation in TESTING_DOCUMENTATION.md
- **AI-Powered Features (October 11, 2025)**: Integrated Google Gemini 2.5 AI across the platform with 5 major AI capabilities:
  - AI Transaction Categorization: Automatically categorizes financial transactions with confidence scores
  - Smart Product Description Generator: Creates professional product descriptions with features and selling points
  - AI Financial Insights: Comprehensive business analysis with insights, recommendations, risks, and opportunities
  - AI Business Assistant: Interactive chat interface for business queries and expert advice
  - Intelligent Invoice Summaries: Generates professional invoice summaries for communications
- **Complete Frontend Redesign**: Built a brand new professional frontend from scratch with comprehensive functionality
- **Modern Design System**: Professional color scheme (blues, purples, clean whites) suitable for business/finance applications
- **Comprehensive Module Coverage**: All 20+ backend features now have fully functional frontend interfaces
- **Enhanced User Experience**: Clean navigation, responsive design, intuitive forms with modals
- **Header & Footer (October 10, 2025)**: Added professional fixed header with search bar, notifications, and user menu. Created comprehensive footer with quick links, support info, and social media links
- **Collapsible Sidebar (October 10, 2025)**: Implemented toggleable sidebar navigation with smooth animations, hamburger menu button, and full mobile responsiveness
- **Multi-Page Application (October 10, 2025)**: Converted from single-page to multi-page architecture with 18 separate HTML pages, proper authentication guards on all protected routes, and server-side routing for better SEO and navigation

## System Architecture

### UI/UX Decisions
The system features a professional, clean UI with a business-appropriate design using blue and purple gradients. Built entirely with Vanilla JavaScript, HTML5, and CSS3, it provides a seamless experience across all devices. The interface includes:
- **Fixed Header**: Professional top navigation bar with logo, global search, notification bell, and user dropdown menu
- **Collapsible Sidebar**: Toggleable navigation menu with hamburger button, smooth animations, and organized categories (Sales, Purchases, Inventory, Finance, Reports, Settings)
- **Modern Dashboard**: Real-time metrics with color-coded stat cards
- **Interactive Tables**: Searchable, sortable data tables with inline actions
- **Modal Forms**: Clean modal dialogs for creating and editing records
- **Professional Footer**: Comprehensive footer with quick links, support information, social media, and legal links
- **Professional Styling**: Business-appropriate color scheme with consistent design patterns
- **Responsive Layout**: Fully responsive design that works on all screen sizes with mobile-optimized sidebar

### Technical Implementations
The backend is developed with FastAPI, a modern Python web framework, ensuring high performance and ease of development. It uses SQLAlchemy as an ORM for robust database interactions and Pydantic for data validation. Security is a priority, implemented through JWT token-based authentication, bcrypt for password hashing, and role-based access control (Admin, Accountant, Inventory Manager). The frontend utilizes Chart.js for real-time, interactive data visualizations and Fetch API for seamless backend communication.

### Feature Specifications
The system offers a comprehensive suite of features:
- **Authentication**: JWT token-based with role-based access control and bcrypt hashing.
- **Dashboard**: Real-time metrics, interactive charts, recent transactions, and low stock alerts.
- **AI-Powered Features**: Google Gemini 2.5 integration providing transaction categorization, product description generation, financial insights and recommendations, interactive business assistant chat, and intelligent invoice summaries. All AI endpoints are JWT-protected with comprehensive error handling and fallback mechanisms. See AI_FEATURES.md for complete documentation.
- **Accounting Module**: Income/expense tracking, customer/supplier management, invoice generation, transaction history, and profit & loss reports. Includes payment tracking, tax management, recurring invoices, multi-currency support, bank reconciliation, and budget management.
- **Inventory Module**: Product CRUD, real-time stock tracking, low-stock alerts, purchase order management, and automatic inventory updates. Features fixed asset tracking, multi-warehouse management, and barcode/QR code generation.
- **Reports & Analytics**: Extensive reporting capabilities with CSV/PDF exports for sales, expenses, inventory, and profit & loss. Advanced analytics include sales forecasting, profit margins, and trend analysis.
- **Enterprise Features**: Audit trails for all operations, batch import/export, and email notifications.

### System Design Choices
The project adopts a modular architecture with a clear separation of concerns between the backend and frontend. The frontend is built as a **multi-page application** with 25 separate HTML pages for different sections including main application pages (login, register, dashboard, customers, suppliers, products, invoices, payments, recurring-invoices, purchases, warehouses, transactions, bank-accounts, budgets, assets, analytics, reports, audit-logs, taxes, currencies) and comprehensive help/support pages (help-center, getting-started, user-guide, features-guide, faq, troubleshooting, common-issues). Each page includes client-side authentication checks via `checkAuth()` and `setCurrentPageUser()` functions, ensuring proper security. The backend is structured with dedicated modules for models, routes, services, and utilities, with FastAPI routes serving each HTML page. The API is fully documented using Swagger/OpenAPI, providing an interactive interface with JWT security schemes and organized tags. The system is designed for scalability, featuring optimized database queries, lazy loading for large datasets, and pagination.

## External Dependencies

### Backend
- **FastAPI**: Web framework.
- **SQLAlchemy**: ORM for PostgreSQL database interactions.
- **PostgreSQL**: Primary database.
- **Pydantic**: Data validation.
- **python-jose**: JWT token handling.
- **passlib**: Password hashing.
- **ReportLab**: PDF generation.
- **Uvicorn**: ASGI server.
- **Google Gemini AI**: AI features powered by Gemini 2.5 Flash and Pro models.

### Frontend
- **Vanilla JavaScript**: Modular JavaScript architecture with separate files for each feature
- **Font Awesome**: Icon library for UI elements
- **Fetch API**: For asynchronous HTTP requests to the backend
- **LocalStorage**: For client-side session management and JWT token storage

### Frontend Structure
The frontend is organized into modular JavaScript files:
- **app.js**: Core authentication, API requests, and shared utilities
- **customers.js**: Customer management functionality
- **suppliers.js**: Supplier management functionality
- **products.js**: Product and inventory management (includes AI description generator)
- **transactions.js**: Financial transaction management (includes AI categorization)
- **invoices.js**: Invoice creation and management (includes AI summary generator)
- **purchases.js**: Purchase order management
- **payments.js**: Payment tracking and recurring invoices
- **settings.js**: Tax and currency configuration
- **finance.js**: Bank accounts, budgets, assets, and warehouses
- **analytics.js**: Analytics dashboard and insights
- **ai-insights.js**: AI financial insights and recommendations dashboard
- **ai-assistant.js**: Interactive AI business assistant chat interface
- **reports.js**: Report generation and batch operations
- **audit.js**: Audit log viewer