# License Lock - Digital Product Protection System

## Overview

License Lock is a Flask-based web application that enables digital product creators to protect their files (PDFs, images, videos) with watermarks and licensing information. The system generates secure download links for buyers, tracks downloads, and provides license management capabilities. It's designed for content creators who need to distribute digital products while maintaining control over access and usage.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templates with Flask for server-side rendering
- **UI Framework**: Bootstrap 5 with dark theme and Bootstrap Icons for consistent styling
- **JavaScript**: Vanilla JavaScript for client-side interactivity including file upload validation, form handling, and progress indicators
- **Responsive Design**: Mobile-first approach using Bootstrap's responsive grid system

### Backend Architecture
- **Web Framework**: Flask with Blueprint-based modular routing (main, auth, license blueprints)
- **Authentication**: Flask-Login for session management with user authentication and authorization
- **File Processing**: Specialized protection modules for different file types:
  - PDFs: PyPDF2 and ReportLab for watermarking
  - Images: Pillow (PIL) for image manipulation and watermarking
  - Videos: FFmpeg for video watermarking and metadata injection
- **Security**: Werkzeug for password hashing and secure filename handling
- **File Management**: Separate directories for uploads and protected files with configurable size limits

### Data Storage
- **Database**: SQLAlchemy ORM with SQLite for development (configurable to PostgreSQL via DATABASE_URL)
- **Schema Design**:
  - Users: Authentication and profile management
  - Licenses: Core licensing information linking users to protected files
  - Downloads: Activity tracking for license usage
- **File Storage**: Local filesystem with organized directory structure (uploads/, protected/)

### Core Features
- **File Protection Pipeline**: Automated watermarking and metadata injection based on file type
- **License Management**: Token-based secure download links with expiration and download limits
- **Access Control**: Role-based permissions with creator-buyer relationships
- **Download Tracking**: Comprehensive logging of file access and usage statistics
- **Dashboard Analytics**: Real-time statistics and license management interface

## External Dependencies

### Core Framework Dependencies
- **Flask**: Web application framework with SQLAlchemy integration
- **Flask-Login**: User session management and authentication
- **Werkzeug**: WSGI utilities and security helpers

### File Processing Libraries
- **PyPDF2**: PDF reading and manipulation for watermarking
- **ReportLab**: PDF generation and advanced document creation
- **Pillow (PIL)**: Image processing and watermarking capabilities
- **FFmpeg**: Video processing and watermarking (system dependency)

### Database and ORM
- **SQLAlchemy**: Database ORM with declarative base model
- **SQLite**: Default database (development)
- **PostgreSQL**: Production database option via DATABASE_URL configuration

### Frontend Assets
- **Bootstrap 5**: CSS framework with Replit dark theme integration
- **Bootstrap Icons**: Icon library for consistent UI elements
- **CDN Dependencies**: External CSS and JavaScript resources for UI components

### System Configuration
- **Environment Variables**: Configurable database URLs, session secrets, and file paths
- **ProxyFix**: WSGI middleware for handling reverse proxy headers
- **File Upload Limits**: Configurable maximum file sizes (default 500MB)
- **Directory Structure**: Automated creation of upload and protected file directories