from App.database import db
from datetime import datetime

class Availability(db.Model):
    """Staff availability model"""
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)  # 0=Monday, 6=Sunday
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    location = db.Column(db.String(200))  # Optional location preference
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    DAY_NAMES = {
        'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3,
        'Friday': 4, 'Saturday': 5, 'Sunday': 6
    }
    
    def __init__(self, staff_id, day_of_week, start_time, end_time, location=None):
        self.staff_id = staff_id
        # Convert day name to number if it's a string
        if isinstance(day_of_week, str):
            self.day_of_week = self.DAY_NAMES.get(day_of_week, 0)
        else:
            self.day_of_week = day_of_week
        self.start_time = start_time
        self.end_time = end_time
        self.location = location
    
    def get_json(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'day_of_week': self.day_of_week,
            'start_time': self.start_time.strftime('%H:%M:%S') if self.start_time else None,
            'end_time': self.end_time.strftime('%H:%M:%S') if self.end_time else None,
            'location': self.location,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def matches_shift(self, shift):
        """Check if this availability matches a shift"""
        if shift.start_time.weekday() != self.day_of_week:
            return False
        if self.location and shift.location != self.location:
            return False
        shift_start = shift.start_time.time()
        shift_end = shift.end_time.time()
        return shift_start >= self.start_time and shift_end <= self.end_time
