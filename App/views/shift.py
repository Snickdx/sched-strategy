from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from datetime import datetime

from App.controllers.shift import (
    create_staff,
    get_all_staff,
    get_staff,
    create_shift,
    get_all_shifts,
    get_shift,
    add_availability,
    add_preference,
    create_bid,
    assign_shift_with_strategy,
    get_shift_assignments,
    get_available_strategies
)

shift_views = Blueprint('shift_views', __name__, template_folder='../templates')

# Staff endpoints
@shift_views.route('/api/staff', methods=['GET'])
@jwt_required()
def get_staff_action():
    """Get all staff members"""
    staff_list = get_all_staff()
    return jsonify([s.get_json() for s in staff_list])

@shift_views.route('/api/staff', methods=['POST'])
@jwt_required()
def create_staff_action():
    """Create a new staff member"""
    data = request.json
    staff = create_staff(
        user_id=data['user_id'],
        name=data['name'],
        email=data['email']
    )
    return jsonify({'message': f"Staff {staff.name} created", 'staff': staff.get_json()}), 201

@shift_views.route('/api/staff/<int:staff_id>', methods=['GET'])
@jwt_required()
def get_staff_by_id_action(staff_id):
    """Get a specific staff member"""
    staff = get_staff(staff_id)
    if not staff:
        return jsonify({'error': 'Staff not found'}), 404
    return jsonify(staff.get_json())

# Shift endpoints
@shift_views.route('/api/shifts', methods=['GET'])
@jwt_required()
def get_shifts_action():
    """Get all shifts"""
    shifts = get_all_shifts()
    return jsonify([s.get_json() for s in shifts])

@shift_views.route('/api/shifts', methods=['POST'])
@jwt_required()
def create_shift_action():
    """Create a new shift"""
    data = request.json
    shift = create_shift(
        title=data['title'],
        location=data['location'],
        start_time=datetime.fromisoformat(data['start_time']),
        end_time=datetime.fromisoformat(data['end_time']),
        required_staff_count=data.get('required_staff_count', 1)
    )
    return jsonify({'message': f"Shift {shift.title} created", 'shift': shift.get_json()}), 201

@shift_views.route('/api/shifts/<int:shift_id>', methods=['GET'])
@jwt_required()
def get_shift_by_id_action(shift_id):
    """Get a specific shift"""
    shift = get_shift(shift_id)
    if not shift:
        return jsonify({'error': 'Shift not found'}), 404
    return jsonify(shift.get_json())

# Availability endpoints
@shift_views.route('/api/staff/<int:staff_id>/availability', methods=['POST'])
@jwt_required()
def add_availability_action(staff_id):
    """Add availability for a staff member"""
    data = request.json
    from datetime import time
    
    availability = add_availability(
        staff_id=staff_id,
        day_of_week=data['day_of_week'],
        start_time=time.fromisoformat(data['start_time']),
        end_time=time.fromisoformat(data['end_time']),
        location=data.get('location')
    )
    return jsonify({'message': 'Availability added', 'availability': availability.get_json()}), 201

@shift_views.route('/api/staff/<int:staff_id>/availability', methods=['GET'])
@jwt_required()
def get_availability_action(staff_id):
    """Get availability for a staff member"""
    staff = get_staff(staff_id)
    if not staff:
        return jsonify({'error': 'Staff not found'}), 404
    return jsonify([a.get_json() for a in staff.availabilities])

# Preference endpoints
@shift_views.route('/api/staff/<int:staff_id>/preferences', methods=['POST'])
@jwt_required()
def add_preference_action(staff_id):
    """Add preference for a staff member"""
    data = request.json
    from datetime import time
    
    preference = add_preference(
        staff_id=staff_id,
        priority=data.get('priority', 1),
        day_of_week=data.get('day_of_week'),
        start_time=time.fromisoformat(data['start_time']) if data.get('start_time') else None,
        end_time=time.fromisoformat(data['end_time']) if data.get('end_time') else None,
        location=data.get('location')
    )
    return jsonify({'message': 'Preference added', 'preference': preference.get_json()}), 201

@shift_views.route('/api/staff/<int:staff_id>/preferences', methods=['GET'])
@jwt_required()
def get_preferences_action(staff_id):
    """Get preferences for a staff member"""
    staff = get_staff(staff_id)
    if not staff:
        return jsonify({'error': 'Staff not found'}), 404
    return jsonify([p.get_json() for p in staff.preferences])

# Bid endpoints
@shift_views.route('/api/shifts/<int:shift_id>/bids', methods=['POST'])
@jwt_required()
def create_bid_action(shift_id):
    """Create a bid for a shift"""
    data = request.json
    bid = create_bid(
        staff_id=data['staff_id'],
        shift_id=shift_id,
        bid_amount=data.get('bid_amount', 0.0)
    )
    return jsonify({'message': 'Bid created', 'bid': bid.get_json()}), 201

@shift_views.route('/api/shifts/<int:shift_id>/bids', methods=['GET'])
@jwt_required()
def get_bids_action(shift_id):
    """Get all bids for a shift"""
    shift = get_shift(shift_id)
    if not shift:
        return jsonify({'error': 'Shift not found'}), 404
    return jsonify([b.get_json() for b in shift.bids])

# Assignment endpoints
@shift_views.route('/api/shifts/<int:shift_id>/assign', methods=['POST'])
@jwt_required()
def assign_shift_action(shift_id):
    """
    Assign staff to a shift using a specific strategy.
    
    Expected JSON:
    {
        "strategy": "availability_first" | "preference_based" | "opt_in_bidding",
        "staff_ids": [1, 2, 3]  // optional, if not provided considers all staff
    }
    """
    data = request.json
    strategy_name = data.get('strategy', 'availability_first')
    staff_ids = data.get('staff_ids')
    
    try:
        assignments = assign_shift_with_strategy(shift_id, strategy_name, staff_ids)
        return jsonify({
            'message': f'Shift assigned using {strategy_name} strategy',
            'assignments': [a.get_json() for a in assignments]
        }), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@shift_views.route('/api/shifts/<int:shift_id>/assignments', methods=['GET'])
@jwt_required()
def get_assignments_action(shift_id):
    """Get all assignments for a shift"""
    assignments = get_shift_assignments(shift_id)
    return jsonify([a.get_json() for a in assignments])

# Strategy endpoints
@shift_views.route('/api/strategies', methods=['GET'])
@jwt_required()
def get_strategies_action():
    """Get all available assignment strategies and their options"""
    strategies = get_available_strategies()
    return jsonify({'strategies': strategies})
