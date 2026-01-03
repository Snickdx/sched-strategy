from flask import jsonify, request
from App.database import db
from App.models import (
    Staff, Shift, Availability, Preference, Bid, ShiftAssignment
)
from App.services.shift_scheduler import ShiftScheduler
from datetime import datetime

def create_staff(user_id, name, email):
    """Create a new staff member"""
    staff = Staff(user_id=user_id, name=name, email=email)
    db.session.add(staff)
    db.session.commit()
    return staff

def get_all_staff():
    """Get all staff members"""
    return Staff.query.all()

def get_staff(staff_id):
    """Get a staff member by ID"""
    return Staff.query.get(staff_id)

def create_shift(title, location, start_time, end_time, required_staff_count=1):
    """Create a new shift"""
    shift = Shift(
        title=title,
        location=location,
        start_time=start_time,
        end_time=end_time,
        required_staff_count=required_staff_count
    )
    db.session.add(shift)
    db.session.commit()
    return shift

def get_all_shifts():
    """Get all shifts"""
    return Shift.query.all()

def get_shift(shift_id):
    """Get a shift by ID"""
    return Shift.query.get(shift_id)

def add_availability(staff_id, day_of_week, start_time, end_time, location=None):
    """Add availability for a staff member"""
    availability = Availability(
        staff_id=staff_id,
        day_of_week=day_of_week,
        start_time=start_time,
        end_time=end_time,
        location=location
    )
    db.session.add(availability)
    db.session.commit()
    return availability

def add_preference(staff_id, priority=1, day_of_week=None, start_time=None, end_time=None, location=None):
    """Add preference for a staff member"""
    preference = Preference(
        staff_id=staff_id,
        priority=priority,
        day_of_week=day_of_week,
        start_time=start_time,
        end_time=end_time,
        location=location
    )
    db.session.add(preference)
    db.session.commit()
    return preference

def create_bid(staff_id, shift_id, bid_amount=0.0):
    """Create a bid for a shift"""
    bid = Bid(staff_id=staff_id, shift_id=shift_id, bid_amount=bid_amount)
    db.session.add(bid)
    db.session.commit()
    return bid

def assign_shift_with_strategy(shift_id, strategy_name='availability_first', staff_ids=None):
    """
    Assign staff to a shift using a specific strategy.
    
    Args:
        shift_id: ID of the shift to assign
        strategy_name: Name of the strategy to use
        staff_ids: Optional list of staff IDs to consider. If None, considers all staff.
    
    Returns:
        List of created assignments
    """
    shift = get_shift(shift_id)
    if not shift:
        raise ValueError(f"Shift {shift_id} not found")
    
    scheduler = ShiftScheduler()
    scheduler.set_strategy_by_name(strategy_name)
    
    if staff_ids:
        available_staff = Staff.query.filter(Staff.id.in_(staff_ids)).all()
    else:
        available_staff = None
    
    assignments = scheduler.assign_shift(shift, available_staff)
    return assignments

def get_shift_assignments(shift_id):
    """Get all assignments for a shift"""
    return ShiftAssignment.query.filter_by(shift_id=shift_id).all()

def get_available_strategies():
    """Get list of available assignment strategies"""
    scheduler = ShiftScheduler()
    strategies = []
    
    for strategy_name in scheduler.get_available_strategies():
        options = scheduler.get_strategy_options(strategy_name)
        strategies.append({
            'name': strategy_name,
            'display_name': options.get('description', strategy_name),
            'options': options.get('options', {})
        })
    
    return strategies
