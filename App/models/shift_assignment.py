from App.database import db
from datetime import datetime

class ShiftAssignment(db.Model):
    """Shift assignment model"""
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    shift_id = db.Column(db.Integer, db.ForeignKey('shift.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, cancelled
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    assigned_by_strategy = db.Column(db.String(50))  # Track which strategy made the assignment
    
    __table_args__ = (db.UniqueConstraint('staff_id', 'shift_id', name='unique_staff_shift_assignment'),)
    
    def __init__(self, staff_id, shift_id, assigned_by_strategy='manual'):
        self.staff_id = staff_id
        self.shift_id = shift_id
        self.assigned_by_strategy = assigned_by_strategy
    
    def get_json(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'shift_id': self.shift_id,
            'status': self.status,
            'assigned_by_strategy': self.assigned_by_strategy,
            'assigned_at': self.assigned_at.isoformat() if self.assigned_at else None
        }
