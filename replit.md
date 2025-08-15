# License Lock - Digital Product Protection System

## Overview

License Lock is a Flask-based web application that enables digital product creators to protect their files (PDFs, images, videos) with watermarks and licensing information. The system generates secure download links for buyers, tracks downloads, and provides license management capabilities. It's designed for content creators who need to distribute digital products while maintaining control over access and usage.

## User Preferences

Preferred communication style: Simple, everyday language.

## Deployment Status

**Ready for Production Deployment:**
- ✅ SEO optimized for Google ranking targeting "protect your digital products" keywords
- ✅ All emojis removed from homepage content per user request
- ✅ Aggressive competitive positioning with "BEST" and "SAFEST" messaging
- ✅ robots.txt, sitemap.xml, and netlify.toml configured for optimal SEO
- ✅ Enhanced meta tags and structured data for search engines
- ✅ 7 individual SEO landing pages for different file types
- ✅ Comprehensive deployment guide created (DEPLOYMENT_GUIDE.md)
- ✅ Complete legal pages suite with latest dates (Privacy Policy, Terms of Service, Cookie Policy, Security, About)
- ✅ Strategic government and authority backlinks for enhanced Google ranking
- ✅ Professional footer with comprehensive legal page links
- ✅ Updated sitemap.xml with all privacy and legal pages
- ✅ Removed Netlify configuration (incompatible with Flask)
- ✅ Optimized for Replit Autoscale Deployments
- ✅ Final SEO audit completed - ready for production deployment

**Ready for Replit Deployment:**
1. Click "Deploy" button in Replit workspace
2. Choose "Autoscale Deployment" for production traffic
3. Configure custom domain digiproductprotector.com
4. Submit sitemap to Google Search Console after deployment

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
- **Universal File Protection**: Comprehensive protection system supporting 40+ file formats including PDFs, eBooks, images, videos, audio, software, archives, and documents
- **Smart Protection Methods**: Adaptive protection based on file type - watermarks for media, license files for archives, metadata for audio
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
- **FFmpeg**: Video and audio processing with metadata injection (system dependency)

### Supported File Types
- **Documents**: PDF, DOC, DOCX, TXT, RTF, ODT (watermarking and license files)
- **eBooks**: EPUB, MOBI, AZW, AZW3, FB2 (metadata and companion license files)
- **Images & Artwork**: JPG, PNG, GIF, SVG, TIFF, WEBP, BMP, PSD, AI, EPS (overlay watermarks)
- **Videos**: MP4, AVI, MOV, MKV, WMV, FLV, WEBM, M4V, 3GP (embedded watermarks)
- **Audio & Music**: MP3, WAV, FLAC, AAC, OGG, M4A, WMA (metadata injection and license files)
- **Archives**: ZIP, RAR, 7Z, TAR, GZ, BZ2, XZ (internal license file injection)
- **Software**: EXE, MSI, DMG, PKG, DEB, RPM, APP (comprehensive license agreements)
- **Other Formats**: JSON, XML, CSV, XLS, XLSX, PPT, PPTX (generic protection with companion files)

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