import os
import uuid
import logging
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from werkzeug.middleware.proxy_fix import ProxyFix
from file_protection import protect_file, get_file_type

# Configure logging
logging.basicConfig(level=logging.DEBUG)

def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
    
    # Configure database
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///license_lock.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["UPLOAD_FOLDER"] = "uploads"
    app.config["PROTECTED_FOLDER"] = "protected"
    app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024
    
    # Initialize extensions
    db = SQLAlchemy(app)
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'
    
    # Create directories
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["PROTECTED_FOLDER"], exist_ok=True)
    
    # Models - defined inside app context to avoid conflicts
    class User(UserMixin, db.Model):
        __tablename__ = 'users'
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        email = db.Column(db.String(120), unique=True, nullable=False)
        password_hash = db.Column(db.String(256), nullable=False)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        def __repr__(self):
            return f'<User {self.email}>'

    class License(db.Model):
        __tablename__ = 'licenses'
        id = db.Column(db.Integer, primary_key=True)
        creator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        buyer_name = db.Column(db.String(100), nullable=False)
        buyer_email = db.Column(db.String(120), nullable=False)
        original_filename = db.Column(db.String(255), nullable=False)
        protected_filename = db.Column(db.String(255), nullable=False)
        file_type = db.Column(db.String(20), nullable=False)
        token = db.Column(db.String(255), unique=True, nullable=False)
        expiry_date = db.Column(db.DateTime, nullable=True)
        status = db.Column(db.String(20), default='active')
        download_limit = db.Column(db.Integer, default=10)
        download_count = db.Column(db.Integer, default=0)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        @property
        def is_valid(self):
            if self.status != 'active':
                return False
            if self.expiry_date and datetime.utcnow() > self.expiry_date:
                return False
            if self.download_limit and self.download_count >= self.download_limit:
                return False
            return True

    class Download(db.Model):
        __tablename__ = 'downloads'
        id = db.Column(db.Integer, primary_key=True)
        license_id = db.Column(db.Integer, db.ForeignKey('licenses.id'), nullable=False)
        ip_address = db.Column(db.String(45), nullable=False)
        user_agent = db.Column(db.Text, nullable=True)
        timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # File extensions
    ALLOWED_EXTENSIONS = {
        'pdf', 'doc', 'docx', 'txt', 'rtf', 'odt', 'epub', 'mobi', 'azw', 'azw3', 'fb2',
        'jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp', 'svg', 'psd', 'ai', 'eps',
        'mp4', 'avi', 'mov', 'mkv', 'wmv', 'flv', 'webm', 'm4v', '3gp',
        'mp3', 'wav', 'flac', 'aac', 'ogg', 'm4a', 'wma',
        'zip', 'rar', '7z', 'tar', 'gz', 'bz2', 'xz',
        'exe', 'msi', 'dmg', 'pkg', 'deb', 'rpm', 'app'
    }

    def allowed_file(filename):
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

    # Routes
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/landing')
    def landing():
        return render_template('digiprotect-landing.html')

    @app.route('/dashboard')
    @login_required
    def dashboard():
        licenses = License.query.filter_by(creator_id=current_user.id).all()
        downloads = Download.query.join(License).filter(License.creator_id == current_user.id).all()
        
        stats = {
            'total_licenses': len(licenses),
            'active_licenses': len([l for l in licenses if l.status == 'active']),
            'total_downloads': sum(l.download_count for l in licenses),
            'recent_downloads': downloads[:10]
        }
        
        return render_template('dashboard.html', licenses=licenses, stats=stats)

    @app.route('/upload')
    @login_required
    def upload():
        return render_template('upload.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password_hash, password):
                login_user(user)
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid email or password.', 'error')
        
        return render_template('login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            name = request.form.get('name')
            email = request.form.get('email')
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            
            if not all([name, email, password, confirm_password]):
                flash('All fields are required.', 'error')
                return render_template('register.html')
            
            if password != confirm_password:
                flash('Passwords do not match.', 'error')
                return render_template('register.html')
            
            if User.query.filter_by(email=email).first():
                flash('Email already registered.', 'error')
                return render_template('register.html')
            
            user = User(
                name=name,
                email=email,
                password_hash=generate_password_hash(password)
            )
            
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash('Registration successful!', 'success')
            return redirect(url_for('dashboard'))
        
        return render_template('register.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('You have been logged out.', 'info')
        return redirect(url_for('index'))

    @app.route('/create_license', methods=['POST'])
    @login_required
    def create_license():
        try:
            buyer_name = request.form.get('buyer_name')
            buyer_email = request.form.get('buyer_email')
            expiry_days = request.form.get('expiry_days', type=int)
            download_limit = request.form.get('download_limit', type=int)
            
            if not all([buyer_name, buyer_email]):
                flash('Buyer name and email are required.', 'error')
                return redirect(url_for('upload'))
            
            if 'file' not in request.files:
                flash('No file selected.', 'error')
                return redirect(url_for('upload'))
            
            file = request.files['file']
            if file.filename == '' or not allowed_file(file.filename):
                flash('Invalid file selected.', 'error')
                return redirect(url_for('upload'))
            
            # Process file
            original_filename = secure_filename(file.filename)
            file_type = get_file_type(original_filename)
            unique_id = str(uuid.uuid4())[:8]
            temp_filename = f"{unique_id}_{original_filename}"
            temp_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_filename)
            file.save(temp_path)
            
            # Protect file
            token = str(uuid.uuid4())
            protected_filename = f"protected_{unique_id}_{original_filename}"
            protected_path = os.path.join(app.config['PROTECTED_FOLDER'], protected_filename)
            
            if not protect_file(temp_path, protected_path, file_type, buyer_name, buyer_email):
                os.remove(temp_path)
                flash('Failed to protect the file.', 'error')
                return redirect(url_for('upload'))
            
            # Create license
            expiry_date = None
            if expiry_days and expiry_days > 0:
                expiry_date = datetime.utcnow() + timedelta(days=expiry_days)
            
            license_record = License(
                creator_id=current_user.id,
                buyer_name=buyer_name,
                buyer_email=buyer_email,
                original_filename=original_filename,
                protected_filename=protected_filename,
                file_type=file_type,
                token=token,
                expiry_date=expiry_date,
                download_limit=download_limit or 10
            )
            
            db.session.add(license_record)
            db.session.commit()
            
            os.remove(temp_path)
            flash('License created successfully!', 'success')
            return redirect(url_for('view_license', license_id=license_record.id))
            
        except Exception as e:
            logging.error(f"License creation error: {e}")
            flash('Failed to create license.', 'error')
            return redirect(url_for('upload'))

    @app.route('/license/<int:license_id>')
    @login_required
    def view_license(license_id):
        license_record = License.query.filter_by(id=license_id, creator_id=current_user.id).first_or_404()
        download_url = url_for('download_file', token=license_record.token, _external=True)
        return render_template('buyer_link.html', license=license_record, download_url=download_url)

    @app.route('/download/<token>')
    def download_file(token):
        license_record = License.query.filter_by(token=token).first_or_404()
        
        if not license_record.is_valid:
            abort(403, "License is not valid or has expired.")
        
        # Log download
        download_log = Download(
            license_id=license_record.id,
            ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
            user_agent=request.user_agent.string
        )
        
        license_record.download_count += 1
        db.session.add(download_log)
        db.session.commit()
        
        # Serve file
        protected_path = os.path.join(app.config['PROTECTED_FOLDER'], license_record.protected_filename)
        if not os.path.exists(protected_path):
            abort(404, "File not found.")
        
        return send_file(protected_path, as_attachment=True, download_name=license_record.original_filename)

    # SEO Pages
    @app.route('/protect/documents')
    def protect_documents():
        return render_template('protect_documents.html')

    @app.route('/protect/ebooks')
    def protect_ebooks():
        return render_template('protect_ebooks.html')

    @app.route('/protect/images')
    def protect_images():
        return render_template('protect_images.html')

    @app.route('/protect/videos')
    def protect_videos():
        return render_template('protect_videos.html')

    @app.route('/protect/audio')
    def protect_audio():
        return render_template('protect_audio.html')

    @app.route('/protect/archives')
    def protect_archives():
        return render_template('protect_archives.html')

    @app.route('/protect/software')
    def protect_software():
        return render_template('protect_software.html')

    @app.route('/privacy-policy')
    def privacy_policy():
        return render_template('privacy_policy.html')

    @app.route('/terms-of-service')
    def terms_of_service():
        return render_template('terms_of_service.html')

    @app.route('/cookie-policy')
    def cookie_policy():
        return render_template('cookie_policy.html')

    @app.route('/security')
    def security():
        return render_template('security.html')

    @app.route('/about')
    def about():
        return render_template('about.html')
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)