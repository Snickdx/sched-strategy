from App.database import db
from datetime import datetime

class Staff(db.Model):
    """Staff member model"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref=db.backref('staff', uselist=False))
    availabilities = db.relationship('Availability', backref='staff', lazy=True, cascade='all, delete-orphan')
    preferences = db.relationship('Preference', backref='staff', lazy=True, cascade='all, delete-orphan')
    bids = db.relationship('Bid', backref='staff', lazy=True, cascade='all, delete-orphan')
    shift_assignments = db.relationship('ShiftAssignment', backref='staff', lazy=True, cascade='all, delete-orphan')
    
    def __init__(self, user_id, name, email):
        self.user_id = user_id
        self.name = name
        self.email = email
    
    def get_json(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
