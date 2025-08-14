from app import db
from flask_login import UserMixin
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from typing import Optional

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    licenses = relationship('License', backref='creator', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.email}>'

class License(db.Model):
    __tablename__ = 'licenses'
    
    id = Column(Integer, primary_key=True)
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    buyer_name = Column(String(100), nullable=False)
    buyer_email = Column(String(120), nullable=False)
    original_filename = Column(String(255), nullable=False)
    protected_filename = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)
    token = Column(String(255), unique=True, nullable=False)
    expiry_date = Column(DateTime, nullable=True)
    status = Column(String(20), default='active')  # active, expired, revoked
    download_limit = Column(Integer, default=10)
    download_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    downloads = relationship('Download', backref='license', lazy=True, cascade='all, delete-orphan')
    
    @property
    def is_valid(self):
        # Check if status is active
        if self.status != 'active':
            return False
        # Check if expired
        if self.expiry_date is not None and datetime.utcnow() > self.expiry_date:
            return False
        # Check if download limit exceeded
        if self.download_limit is not None and self.download_count >= self.download_limit:
            return False
        return True
    
    def __repr__(self):
        return f'<License {self.token[:8]}...>'

class Download(db.Model):
    __tablename__ = 'downloads'
    
    id = Column(Integer, primary_key=True)
    license_id = Column(Integer, ForeignKey('licenses.id'), nullable=False)
    ip_address = Column(String(45), nullable=False)
    user_agent = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Download {self.id} - {self.ip_address}>'
