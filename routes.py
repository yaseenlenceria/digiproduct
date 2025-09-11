import os
import uuid
import logging
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, abort, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from app import db
from models import User, License, Download
from file_protection import protect_file, get_file_type

# Create blueprints
main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__)
license_bp = Blueprint('license', __name__)

# Comprehensive list of allowed file extensions
ALLOWED_EXTENSIONS = {
    # Documents & eBooks
    'pdf', 'doc', 'docx', 'txt', 'rtf', 'odt', 'epub', 'mobi', 'azw', 'azw3', 'fb2',
    # Images & Artwork
    'jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp', 'svg', 'psd', 'ai', 'eps',
    # Videos
    'mp4', 'avi', 'mov', 'mkv', 'wmv', 'flv', 'webm', 'm4v', '3gp',
    # Audio & Music
    'mp3', 'wav', 'flac', 'aac', 'ogg', 'm4a', 'wma',
    # Archives & Software
    'zip', 'rar', '7z', 'tar', 'gz', 'bz2', 'xz',
    'exe', 'msi', 'dmg', 'pkg', 'deb', 'rpm', 'app',
    # Other common formats
    'json', 'xml', 'csv', 'xls', 'xlsx', 'ppt', 'pptx'
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Main routes
@main_bp.route('/')
def index():
    return render_template('digiprotect-landing.html')

@main_bp.route('/classic')
def classic():
    return render_template('index.html')

@main_bp.route('/components')
def components():
    return render_template('component-showcase.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    licenses = License.query.filter_by(creator_id=current_user.id).order_by(License.created_at.desc()).all()
    downloads = Download.query.join(License).filter(License.creator_id == current_user.id).order_by(Download.timestamp.desc()).all()
    
    # Calculate comprehensive statistics
    total_licenses = len(licenses)
    active_licenses = len([l for l in licenses if l.status == 'active'])
    expired_licenses = len([l for l in licenses if l.status == 'expired'])
    total_downloads = sum(l.download_count for l in licenses)
    
    # File type analytics
    file_types = {}
    for license in licenses:
        ext = license.original_filename.split('.')[-1].lower() if '.' in license.original_filename else 'unknown'
        file_types[ext] = file_types.get(ext, 0) + 1
    
    # Top performing files
    top_files = sorted(licenses, key=lambda x: x.download_count, reverse=True)[:5]
    
    # Recent activity
    recent_downloads = downloads[:10]
    
    # Monthly downloads
    current_month = datetime.now().month
    monthly_downloads = len([d for d in downloads if d.timestamp.month == current_month])
    
    # Download trends (last 7 days)
    today = datetime.now()
    download_trends = []
    for i in range(7):
        date = today - timedelta(days=i)
        day_downloads = len([d for d in downloads if d.timestamp.date() == date.date()])
        download_trends.append({
            'date': date.strftime('%m/%d'),
            'downloads': day_downloads
        })
    download_trends.reverse()
    
    # Geographic insights (if you track IP locations)
    countries = {}
    for download in downloads:
        # This would require IP geolocation - placeholder for now
        country = getattr(download, 'country', 'Unknown')
        countries[country] = countries.get(country, 0) + 1
    
    # Protection methods used
    protection_methods = {}
    for license in licenses:
        method = getattr(license, 'protection_method', 'Watermark')
        protection_methods[method] = protection_methods.get(method, 0) + 1
    
    stats = {
        'total_licenses': total_licenses,
        'active_licenses': active_licenses,
        'expired_licenses': expired_licenses,
        'total_downloads': total_downloads,
        'monthly_downloads': monthly_downloads,
        'avg_downloads_per_file': round(total_downloads / max(total_licenses, 1), 1),
        'conversion_rate': round((total_downloads / max(total_licenses, 1)) * 100, 1),
        'file_types': file_types,
        'top_files': top_files,
        'recent_downloads': recent_downloads,
        'download_trends': download_trends,
        'countries': countries,
        'protection_methods': protection_methods
    }
    
    return render_template('dashboard.html', licenses=licenses, stats=stats)

@main_bp.route('/upload')
@login_required
def upload():
    return render_template('upload.html')

# SEO-optimized protection pages
@main_bp.route('/protect/documents')
def protect_documents():
    return render_template('protect_documents.html')

@main_bp.route('/protect/ebooks')
def protect_ebooks():
    return render_template('protect_ebooks.html')

@main_bp.route('/protect/images')
def protect_images():
    return render_template('protect_images.html')

@main_bp.route('/protect/videos')
def protect_videos():
    return render_template('protect_videos.html')

@main_bp.route('/protect/audio')
def protect_audio():
    return render_template('protect_audio.html')

@main_bp.route('/protect/archives')
def protect_archives():
    return render_template('protect_archives.html')

@main_bp.route('/protect/software')
def protect_software():
    return render_template('protect_software.html')

@main_bp.route('/privacy-policy')
def privacy_policy():
    return render_template('privacy_policy.html')

@main_bp.route('/terms-of-service')
def terms_of_service():
    return render_template('terms_of_service.html')

@main_bp.route('/cookie-policy')
def cookie_policy():
    return render_template('cookie_policy.html')

@main_bp.route('/security')
def security():
    return render_template('security.html')

@main_bp.route('/about')
def about():
    return render_template('about.html')

# Authentication routes
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not all([name, email, password, confirm_password]):
            flash('All fields are required.', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('register.html')
        
        if password and len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('register.html')
        
        # Check if user exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email address already registered.', 'error')
            return render_template('register.html')
        
        # Create new user
        if password:
            password_hash = generate_password_hash(password)
            user = User()
            user.name = name
            user.email = email
            user.password_hash = password_hash
        
        try:
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash('Registration successful! Welcome to License Lock.', 'success')
            return redirect(url_for('main.dashboard'))
        except Exception as e:
            db.session.rollback()
            logging.error(f"Registration error: {e}")
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember_me = request.form.get('remember_me') == 'on'
        
        if not email or not password:
            flash('Email and password are required.', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=remember_me)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('main.dashboard'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))

# License routes
@license_bp.route('/create', methods=['POST'])
@login_required
def create_license():
    try:
        # Get form data
        buyer_name = request.form.get('buyer_name')
        buyer_email = request.form.get('buyer_email')
        expiry_days = request.form.get('expiry_days', type=int)
        download_limit = request.form.get('download_limit', type=int)
        
        # Validate form data
        if not all([buyer_name, buyer_email]):
            flash('Buyer name and email are required.', 'error')
            return redirect(url_for('main.upload'))
        
        # Handle file upload
        if 'file' not in request.files:
            flash('No file selected.', 'error')
            return redirect(url_for('main.upload'))
        
        file = request.files['file']
        if file.filename == '':
            flash('No file selected.', 'error')
            return redirect(url_for('main.upload'))
        
        if not allowed_file(file.filename):
            flash('File type not supported. Please upload PDF, image, or video files.', 'error')
            return redirect(url_for('main.upload'))
        
        # Secure filename and save original
        if file.filename:
            original_filename = secure_filename(file.filename)
            file_type = get_file_type(original_filename)
        else:
            flash('Invalid file selected.', 'error')
            return redirect(url_for('main.upload'))
        
        # Create unique filename
        unique_id = str(uuid.uuid4())[:8]
        temp_filename = f"{unique_id}_{original_filename}"
        temp_path = os.path.join(current_app.config['UPLOAD_FOLDER'], temp_filename)
        file.save(temp_path)
        
        # Generate token and protected filename
        token = str(uuid.uuid4())
        protected_filename = f"protected_{unique_id}_{original_filename}"
        protected_path = os.path.join(current_app.config['PROTECTED_FOLDER'], protected_filename)
        
        # Protect the file
        success = protect_file(temp_path, protected_path, file_type, buyer_name, buyer_email)
        
        if not success:
            os.remove(temp_path)
            flash('Failed to protect the file. Please try again.', 'error')
            return redirect(url_for('main.upload'))
        
        # Calculate expiry date
        expiry_date = None
        if expiry_days and expiry_days > 0:
            expiry_date = datetime.utcnow() + timedelta(days=expiry_days)
        
        # Create license record
        license_record = License()
        license_record.creator_id = current_user.id
        license_record.buyer_name = buyer_name
        license_record.buyer_email = buyer_email
        license_record.original_filename = original_filename
        license_record.protected_filename = protected_filename
        license_record.file_type = file_type
        license_record.token = token
        license_record.expiry_date = expiry_date
        license_record.download_limit = download_limit if download_limit and download_limit > 0 else 10
        
        db.session.add(license_record)
        db.session.commit()
        
        # Clean up temporary file
        os.remove(temp_path)
        
        flash('License created successfully!', 'success')
        return redirect(url_for('license.view_license', license_id=license_record.id))
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"License creation error: {e}")
        flash('Failed to create license. Please try again.', 'error')
        return redirect(url_for('main.upload'))

@license_bp.route('/view/<int:license_id>')
@login_required
def view_license(license_id):
    license_record = License.query.filter_by(id=license_id, creator_id=current_user.id).first_or_404()
    download_url = url_for('license.download_file', token=license_record.token, _external=True)
    return render_template('buyer_link.html', license=license_record, download_url=download_url)

@license_bp.route('/revoke/<int:license_id>')
@login_required
def revoke_license(license_id):
    license_record = License.query.filter_by(id=license_id, creator_id=current_user.id).first_or_404()
    license_record.status = 'revoked'
    db.session.commit()
    flash('License has been revoked.', 'success')
    return redirect(url_for('main.dashboard'))

@license_bp.route('/download/<token>')
def download_file(token):
    license_record = License.query.filter_by(token=token).first_or_404()
    
    # Check if license is valid
    if not license_record.is_valid:
        if license_record.status == 'revoked':
            abort(403, "This license has been revoked.")
        elif license_record.status == 'expired' or (license_record.expiry_date and datetime.utcnow() > license_record.expiry_date):
            abort(403, "This license has expired.")
        elif license_record.download_limit and license_record.download_count >= license_record.download_limit:
            abort(403, "Download limit exceeded.")
        else:
            abort(403, "License is not valid.")
    
    # Log the download
    download_log = Download()
    download_log.license_id = license_record.id
    download_log.ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
    download_log.user_agent = request.user_agent.string
    
    # Increment download count
    license_record.download_count += 1
    
    db.session.add(download_log)
    db.session.commit()
    
    # Serve the protected file
    protected_path = os.path.join(current_app.config['PROTECTED_FOLDER'], license_record.protected_filename)
    
    if not os.path.exists(protected_path):
        abort(404, "File not found.")
    
    return send_file(protected_path, as_attachment=True, download_name=license_record.original_filename)
