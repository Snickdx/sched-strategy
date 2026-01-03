from App.database import db
from datetime import datetime

class Bid(db.Model):
    """Bid model for opt-in/bidding system"""
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    shift_id = db.Column(db.Integer, db.ForeignKey('shift.id'), nullable=False)
    bid_amount = db.Column(db.Float, default=0.0)  # Can represent priority, points, or actual bid
    notes = db.Column(db.String(500))  # Optional notes from staff
    status = db.Column(db.String(20), default='pending')  # pending, accepted, rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('staff_id', 'shift_id', name='unique_staff_shift_bid'),)
    
    def __init__(self, staff_id, shift_id, bid_amount=0.0, notes=''):
        self.staff_id = staff_id
        self.shift_id = shift_id
        self.bid_amount = bid_amount
        self.notes = notes
    
    def get_json(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'shift_id': self.shift_id,
            'bid_amount': self.bid_amount,
            'notes': self.notes,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
