from App.database import db
from datetime import datetime

class Preference(db.Model):
    """Staff preference model for shifts"""
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    preferred_days = db.Column(db.String(200))  # Comma-separated day names
    preferred_start_time = db.Column(db.Time)  # Preferred start time, None = any time
    preferred_end_time = db.Column(db.Time)  # Preferred end time, None = any time
    preferred_locations = db.Column(db.String(500))  # Comma-separated locations
    priority_level = db.Column(db.Integer, default=1)  # Higher number = higher priority
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    DAY_NAMES = {
        'Monday': 0, 'Tuesday': 1, 'Wednesday': 2, 'Thursday': 3,
        'Friday': 4, 'Saturday': 5, 'Sunday': 6
    }
    
    def __init__(self, staff_id, priority_level=1, preferred_days=None, preferred_start_time=None, 
                 preferred_end_time=None, preferred_locations=None):
        self.staff_id = staff_id
        self.priority_level = priority_level
        self.preferred_days = preferred_days
        self.preferred_start_time = preferred_start_time
        self.preferred_end_time = preferred_end_time
        self.preferred_locations = preferred_locations
    
    def get_json(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'preferred_days': self.preferred_days,
            'preferred_start_time': self.preferred_start_time.strftime('%H:%M:%S') if self.preferred_start_time else None,
            'preferred_end_time': self.preferred_end_time.strftime('%H:%M:%S') if self.preferred_end_time else None,
            'preferred_locations': self.preferred_locations,
            'priority_level': self.priority_level,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def calculate_match_score(self, shift):
        """Calculate how well this preference matches a shift (higher = better match)"""
        score = 0
        
        # Day match
        if self.preferred_days:
            day_list = [d.strip() for d in self.preferred_days.split(',')]
            shift_day_num = shift.start_time.weekday()
            # Check if shift day matches any preferred day
            for day_name in day_list:
                if self.DAY_NAMES.get(day_name) == shift_day_num:
                    score += 10
                    break
        else:
            score += 5  # No preference = neutral score
        
        # Location match
        if self.preferred_locations:
            location_list = [loc.strip() for loc in self.preferred_locations.split(',')]
            if shift.location in location_list:
                score += 10
        else:
            score += 5  # No preference = neutral score
        
        # Time match
        if self.preferred_start_time and self.preferred_end_time:
            shift_start = shift.start_time.time()
            shift_end = shift.end_time.time()
            # Check if shift times overlap with preference
            if shift_start >= self.preferred_start_time and shift_end <= self.preferred_end_time:
                score += 10
            elif shift_start < self.preferred_end_time and shift_end > self.preferred_start_time:
                score += 5  # Partial overlap
        else:
            score += 5  # No time preference = neutral score
        
        # Multiply by priority
        return score * self.priority_level
