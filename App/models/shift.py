from App.database import db
from datetime import datetime

class Shift(db.Model):
    """Shift model representing a work shift"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    required_staff_count = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(20), default='open')  # open, assigned, completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    assignments = db.relationship('ShiftAssignment', backref='shift', lazy=True, cascade='all, delete-orphan')
    bids = db.relationship('Bid', backref='shift', lazy=True, cascade='all, delete-orphan')
    
    def __init__(self, title, location, start_time, end_time, required_staff_count=1):
        self.title = title
        self.location = location
        self.start_time = start_time
        self.end_time = end_time
        self.required_staff_count = required_staff_count
    
    def get_json(self):
        return {
            'id': self.id,
            'title': self.title,
            'location': self.location,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'required_staff_count': self.required_staff_count,
            'status': self.status,
            'assigned_count': len([a for a in self.assignments if a.status == 'confirmed']),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def is_fully_staffed(self):
        """Check if shift has required number of staff"""
        confirmed_count = len([a for a in self.assignments if a.status == 'confirmed'])
        return confirmed_count >= self.required_staff_count
