import click, pytest, sys
import json
from datetime import datetime
from flask.cli import with_appcontext, AppGroup

from App.database import db, get_migrate
from App.models import User, Staff, Shift, Availability, Preference, Bid, ShiftAssignment
from App.main import create_app
from App.controllers import ( create_user, get_all_users_json, get_all_users, initialize )
from App.services.shift_scheduler import ShiftScheduler


# This commands file allow you to create convenient CLI commands for testing controllers

app = create_app()
migrate = get_migrate(app)

# This command creates and initializes the database
@app.cli.command("init", help="Creates and initializes the database with sample data")
def init():
    initialize()
    print('database intialized')
    
    # Load sample data automatically
    print('\nLoading sample data...')
    
    try:
        # Load staff
        with open('data/staff.json', 'r') as f:
            staff_data = json.load(f)
        
        created_staff = []
        for s in staff_data:
            user = User.query.filter_by(username=s['username']).first()
            if not user:
                user = User(username=s['username'], password=s['password'])
                db.session.add(user)
                db.session.flush()
            
            staff = Staff.query.filter_by(email=s['email']).first()
            if not staff:
                staff = Staff(user_id=user.id, name=s['name'], email=s['email'])
                db.session.add(staff)
                created_staff.append(staff)
        
        db.session.commit()
        print(f'  ✓ Loaded {len(created_staff)} staff members')
        
        # Load shifts
        with open('data/shifts.json', 'r') as f:
            shifts_data = json.load(f)
        
        created_shifts = []
        for shift_data in shifts_data:
            shift = Shift(
                title=shift_data['title'],
                location=shift_data['location'],
                start_time=datetime.strptime(shift_data['start_time'], '%Y-%m-%d %H:%M:%S'),
                end_time=datetime.strptime(shift_data['end_time'], '%Y-%m-%d %H:%M:%S'),
                required_staff_count=shift_data['required_staff_count']
            )
            db.session.add(shift)
            created_shifts.append(shift)
        
        db.session.commit()
        print(f'  ✓ Loaded {len(created_shifts)} shifts')
        
        # Load availability data
        with open('data/availability_first_input.json', 'r') as f:
            avail_data = json.load(f)
        
        count = 0
        for avail in avail_data['availabilities']:
            staff = Staff.query.filter_by(email=avail['staff_email']).first()
            if staff:
                availability = Availability(
                    staff_id=staff.id,
                    day_of_week=avail['day_of_week'],
                    start_time=datetime.strptime(avail['start_time'], '%H:%M:%S').time(),
                    end_time=datetime.strptime(avail['end_time'], '%H:%M:%S').time(),
                    location=avail.get('location')
                )
                db.session.add(availability)
                count += 1
        
        db.session.commit()
        print(f'  ✓ Loaded {count} availability records')
        
        # Load preference data
        with open('data/preference_based_input.json', 'r') as f:
            pref_data = json.load(f)
        
        count = 0
        for pref in pref_data['preferences']:
            staff = Staff.query.filter_by(email=pref['staff_email']).first()
            if staff:
                preference = Preference(
                    staff_id=staff.id,
                    preferred_days=','.join(pref['preferred_days']),
                    preferred_locations=','.join(pref['preferred_locations']),
                    preferred_start_time=datetime.strptime(pref['preferred_start_time'], '%H:%M:%S').time(),
                    preferred_end_time=datetime.strptime(pref['preferred_end_time'], '%H:%M:%S').time(),
                    priority_level=pref.get('priority_level', 3)
                )
                db.session.add(preference)
                count += 1
        
        db.session.commit()
        print(f'  ✓ Loaded {count} preference records')
        
        # Load bid data
        with open('data/opt_in_bidding_input.json', 'r') as f:
            bid_data = json.load(f)
        
        count = 0
        for bid_info in bid_data['bids']:
            staff = Staff.query.filter_by(email=bid_info['staff_email']).first()
            shift = Shift.query.filter_by(title=bid_info['shift_title']).first()
            if staff and shift:
                bid = Bid(
                    staff_id=staff.id,
                    shift_id=shift.id,
                    bid_amount=bid_info['bid_amount'],
                    notes=bid_info.get('notes', '')
                )
                db.session.add(bid)
                count += 1
        
        db.session.commit()
        print(f'  ✓ Loaded {count} bid records')
        
        print('\n✓ Initialization complete! All sample data loaded.')
        print('  You can now run: flask schedule generate-roster <strategy>')
        
    except FileNotFoundError as e:
        print(f'\n⚠ Warning: Could not load sample data - {e}')
        print('  Database initialized but no sample data loaded.')
    except Exception as e:
        print(f'\n⚠ Warning: Error loading sample data - {e}')
        db.session.rollback()

'''
User Commands
'''

# Commands can be organized using groups

# create a group, it would be the first argument of the comand
# eg : flask user <command>
user_cli = AppGroup('user', help='User object commands') 

# Then define the command and any parameters and annotate it with the group (@)
@user_cli.command("create", help="Creates a user")
@click.argument("username", default="rob")
@click.argument("password", default="robpass")
def create_user_command(username, password):
    create_user(username, password)
    print(f'{username} created!')

# this command will be : flask user create bob bobpass

@user_cli.command("list", help="Lists users in the database")
@click.argument("format", default="string")
def list_user_command(format):
    if format == 'string':
        print(get_all_users())
    else:
        print(get_all_users_json())

app.cli.add_command(user_cli) # add the group to the cli

'''
Test Commands
'''

test = AppGroup('test', help='Testing commands') 

@test.command("user", help="Run User tests")
@click.argument("type", default="all")
def user_tests_command(type):
    if type == "unit":
        sys.exit(pytest.main(["-k", "UserUnitTests"]))
    elif type == "int":
        sys.exit(pytest.main(["-k", "UserIntegrationTests"]))
    else:
        sys.exit(pytest.main(["-k", "App"]))
    

app.cli.add_command(test)

'''
Scheduler Commands - Strategy Pattern Implementation
'''

scheduler_cli = AppGroup('schedule', help='Shift scheduling commands using strategy pattern')

@scheduler_cli.command("load-data", help="Load staff and shifts from JSON files")
@click.option("--staff-file", default="data/staff.json", help="Path to staff JSON file")
@click.option("--shifts-file", default="data/shifts.json", help="Path to shifts JSON file")
def load_data_command(staff_file, shifts_file):
    """Load staff and shifts from JSON files"""
    try:
        # Load and create staff
        with open(staff_file, 'r') as f:
            staff_data = json.load(f)
        
        created_staff = []
        for s in staff_data:
            # Create user first
            user = User.query.filter_by(username=s['username']).first()
            if not user:
                user = User(username=s['username'], password=s['password'])
                db.session.add(user)
                db.session.flush()
            
            # Check if staff already exists
            staff = Staff.query.filter_by(email=s['email']).first()
            if not staff:
                staff = Staff(user_id=user.id, name=s['name'], email=s['email'])
                db.session.add(staff)
                created_staff.append(staff)
        
        db.session.commit()
        print(f"✓ Loaded {len(created_staff)} staff members")
        
        # Load and create shifts
        with open(shifts_file, 'r') as f:
            shifts_data = json.load(f)
        
        created_shifts = []
        for shift_data in shifts_data:
            shift = Shift(
                title=shift_data['title'],
                location=shift_data['location'],
                start_time=datetime.strptime(shift_data['start_time'], '%Y-%m-%d %H:%M:%S'),
                end_time=datetime.strptime(shift_data['end_time'], '%Y-%m-%d %H:%M:%S'),
                required_staff_count=shift_data['required_staff_count']
            )
            db.session.add(shift)
            created_shifts.append(shift)
        
        db.session.commit()
        print(f"✓ Loaded {len(created_shifts)} shifts")
        print("Data loaded successfully!")
        
    except FileNotFoundError as e:
        print(f"✗ Error: File not found - {e}")
    except Exception as e:
        print(f"✗ Error loading data: {e}")
        db.session.rollback()

@scheduler_cli.command("load-strategy-data", help="Load strategy-specific data (availabilities, preferences, or bids)")
@click.argument("input_file")
def load_strategy_data_command(input_file):
    """Load strategy-specific data from JSON file"""
    try:
        with open(input_file, 'r') as f:
            data = json.load(f)
        
        strategy = data.get('strategy')
        print(f"Loading data for strategy: {strategy}")
        
        if strategy == 'availability_first':
            load_availabilities(data['availabilities'])
        elif strategy == 'preference_based':
            load_preferences(data['preferences'])
        elif strategy == 'opt_in_bidding':
            load_bids(data['bids'])
        else:
            print(f"✗ Unknown strategy: {strategy}")
            return
        
        print(f"✓ Strategy data loaded successfully!")
        
    except FileNotFoundError:
        print(f"✗ Error: File not found - {input_file}")
    except Exception as e:
        print(f"✗ Error loading strategy data: {e}")
        db.session.rollback()

def load_availabilities(availabilities_data):
    """Load availability data"""
    count = 0
    for avail_data in availabilities_data:
        staff = Staff.query.filter_by(email=avail_data['staff_email']).first()
        if not staff:
            print(f"⚠ Warning: Staff not found for {avail_data['staff_email']}")
            continue
        
        availability = Availability(
            staff_id=staff.id,
            day_of_week=avail_data['day_of_week'],
            start_time=datetime.strptime(avail_data['start_time'], '%H:%M:%S').time(),
            end_time=datetime.strptime(avail_data['end_time'], '%H:%M:%S').time(),
            location=avail_data.get('location')
        )
        db.session.add(availability)
        count += 1
    
    db.session.commit()
    print(f"  ✓ Loaded {count} availability records")

def load_preferences(preferences_data):
    """Load preference data"""
    count = 0
    for pref_data in preferences_data:
        staff = Staff.query.filter_by(email=pref_data['staff_email']).first()
        if not staff:
            print(f"⚠ Warning: Staff not found for {pref_data['staff_email']}")
            continue
        
        preference = Preference(
            staff_id=staff.id,
            preferred_days=','.join(pref_data['preferred_days']),
            preferred_locations=','.join(pref_data['preferred_locations']),
            preferred_start_time=datetime.strptime(pref_data['preferred_start_time'], '%H:%M:%S').time(),
            preferred_end_time=datetime.strptime(pref_data['preferred_end_time'], '%H:%M:%S').time(),
            priority_level=pref_data.get('priority_level', 3)
        )
        db.session.add(preference)
        count += 1
    
    db.session.commit()
    print(f"  ✓ Loaded {count} preference records")

def load_bids(bids_data):
    """Load bid data"""
    count = 0
    for bid_data in bids_data:
        staff = Staff.query.filter_by(email=bid_data['staff_email']).first()
        if not staff:
            print(f"⚠ Warning: Staff not found for {bid_data['staff_email']}")
            continue
        
        shift = Shift.query.filter_by(title=bid_data['shift_title']).first()
        if not shift:
            print(f"⚠ Warning: Shift not found for {bid_data['shift_title']}")
            continue
        
        bid = Bid(
            staff_id=staff.id,
            shift_id=shift.id,
            bid_amount=bid_data['bid_amount'],
            notes=bid_data.get('notes', '')
        )
        db.session.add(bid)
        count += 1
    
    db.session.commit()
    print(f"  ✓ Loaded {count} bid records")

@scheduler_cli.command("generate-roster", help="Generate a 5-day roster for all staff using specified strategy")
@click.argument("strategy", type=click.Choice(['availability_first', 'preference_based', 'opt_in_bidding']))
@click.option("--start-date", help="Start date (YYYY-MM-DD), defaults to next Monday")
def generate_roster_command(strategy, start_date):
    """Generate a 5-day work roster for all staff"""
    try:
        # Initialize scheduler with strategy
        scheduler = ShiftScheduler()
        scheduler.set_strategy_by_name(strategy)
        
        print(f"\n{'='*80}")
        print(f"5-DAY ROSTER GENERATION")
        print(f"Strategy: {scheduler.get_current_strategy().get_strategy_name()}")
        print(f"{'='*80}\n")
        
        # Parse or default start date
        if start_date:
            from datetime import datetime as dt
            base_date = dt.strptime(start_date, '%Y-%m-%d')
        else:
            # Default to next Monday
            from datetime import datetime as dt, timedelta
            today = dt.now()
            days_ahead = 0 - today.weekday()  # Monday is 0
            if days_ahead <= 0:
                days_ahead += 7
            base_date = today + timedelta(days=days_ahead)
        
        print(f"Roster Period: {base_date.strftime('%Y-%m-%d')} to {(base_date + timedelta(days=4)).strftime('%Y-%m-%d')}")
        print()
        
        # Get all staff
        all_staff = Staff.query.all()
        if not all_staff:
            print("✗ No staff members found")
            return
        
        # Generate shifts for 5 days (3 shifts per day)
        from datetime import timedelta
        shift_templates = [
            {"title": "Morning Shift", "start_hour": 8, "end_hour": 16, "required": 2},
            {"title": "Afternoon Shift", "start_hour": 16, "end_hour": 23, "required": 2},
            {"title": "Night Shift", "start_hour": 23, "end_hour": 7, "required": 1}
        ]
        
        locations = ["Main Office", "Branch Office"]
        all_shifts = []
        
        # Create shifts for 5 days
        for day in range(5):
            current_date = base_date + timedelta(days=day)
            for idx, template in enumerate(shift_templates):
                # Alternate locations
                location = locations[day % len(locations)]
                
                start_dt = current_date.replace(hour=template["start_hour"], minute=0, second=0)
                if template["end_hour"] < template["start_hour"]:
                    # Night shift crosses midnight
                    end_dt = (current_date + timedelta(days=1)).replace(hour=template["end_hour"], minute=0, second=0)
                else:
                    end_dt = current_date.replace(hour=template["end_hour"], minute=0, second=0)
                
                shift = Shift(
                    title=template["title"],
                    location=location,
                    start_time=start_dt,
                    end_time=end_dt,
                    required_staff_count=template["required"]
                )
                db.session.add(shift)
                all_shifts.append(shift)
        
        db.session.commit()
        
        # Assign all shifts using the strategy
        total_assignments = 0
        day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        
        for day in range(5):
            day_shifts = all_shifts[day*3:(day+1)*3]
            current_date = base_date + timedelta(days=day)
            
            print(f"\n{'─'*80}")
            print(f"{day_names[day]}, {current_date.strftime('%B %d, %Y')}")
            print(f"{'─'*80}")
            
            for shift in day_shifts:
                assignments = scheduler.assign_shift(shift, all_staff)
                
                print(f"\n  {shift.title} ({shift.location})")
                print(f"  Time: {shift.start_time.strftime('%H:%M')} - {shift.end_time.strftime('%H:%M')}")
                print(f"  Required: {shift.required_staff_count} staff")
                
                if assignments:
                    print(f"  Assigned:")
                    for assignment in assignments:
                        staff = Staff.query.get(assignment.staff_id)
                        print(f"    ✓ {staff.name}")
                    total_assignments += len(assignments)
                else:
                    print(f"    ⚠ Understaffed")
        
        # Print summary
        print(f"\n{'='*80}")
        print(f"ROSTER SUMMARY")
        print(f"{'='*80}")
        print(f"Total Shifts Created: {len(all_shifts)}")
        print(f"Total Assignments Made: {total_assignments}")
        print(f"Strategy Used: {scheduler.get_current_strategy().get_strategy_name()}")
        
        # Staff workload summary
        print(f"\n{'─'*80}")
        print(f"STAFF WORKLOAD")
        print(f"{'─'*80}")
        for staff in all_staff:
            staff_assignments = [a for a in staff.shift_assignments if a.status == 'confirmed']
            print(f"{staff.name}: {len(staff_assignments)} shifts")
        
        print(f"\n✓ 5-day roster generated successfully!\n")
        
    except ValueError as e:
        print(f"✗ Error: {e}")
    except Exception as e:
        print(f"✗ Error generating roster: {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()

@scheduler_cli.command("list-strategies", help="List available scheduling strategies")
def list_strategies_command():
    """List all available scheduling strategies"""
    scheduler = ShiftScheduler()
    strategies = scheduler.get_available_strategies()
    
    print("Available Scheduling Strategies:")
    print("=" * 50)
    for strategy_name in strategies:
        scheduler.set_strategy_by_name(strategy_name)
        strategy = scheduler.get_current_strategy()
        print(f"  • {strategy.get_strategy_name()}")
        print(f"    Command: {strategy_name}")
        print()

@scheduler_cli.command("view-roster", help="View the current roster in a formatted table")
def view_roster_command():
    """View current roster in a formatted table"""
    try:
        shifts = Shift.query.order_by(Shift.start_time).all()
        
        if not shifts:
            print("No roster found. Generate one first with 'flask schedule generate-roster'")
            return
        
        print(f"\n{'='*100}")
        print(f"CURRENT ROSTER")
        print(f"{'='*100}\n")
        
        # Group by date
        from datetime import datetime as dt
        shifts_by_date = {}
        for shift in shifts:
            date_key = shift.start_time.date()
            if date_key not in shifts_by_date:
                shifts_by_date[date_key] = []
            shifts_by_date[date_key].append(shift)
        
        # Display each day
        for date_key in sorted(shifts_by_date.keys()):
            day_shifts = shifts_by_date[date_key]
            print(f"\n{date_key.strftime('%A, %B %d, %Y')}")
            print(f"{'─'*100}")
            print(f"{'Shift':<20} {'Location':<15} {'Time':<20} {'Required':<10} {'Assigned Staff'}")
            print(f"{'─'*100}")
            
            for shift in day_shifts:
                confirmed = [a for a in shift.assignments if a.status == 'confirmed']
                staff_names = [Staff.query.get(a.staff_id).name for a in confirmed]
                staff_str = ", ".join(staff_names) if staff_names else "UNDERSTAFFED"
                
                time_str = f"{shift.start_time.strftime('%H:%M')}-{shift.end_time.strftime('%H:%M')}"
                print(f"{shift.title:<20} {shift.location:<15} {time_str:<20} {shift.required_staff_count:<10} {staff_str}")
        
        print(f"\n{'='*100}\n")
        
    except Exception as e:
        print(f"✗ Error viewing roster: {e}")

@scheduler_cli.command("reset", help="Reset all assignments (keeps staff and shifts)")
def reset_assignments_command():
    """Reset all shift assignments"""
    try:
        # Delete all assignments
        ShiftAssignment.query.delete()
        
        # Reset shift status
        shifts = Shift.query.all()
        for shift in shifts:
            shift.status = 'open'
        
        # Delete all bids, availabilities, and preferences
        Bid.query.delete()
        Availability.query.delete()
        Preference.query.delete()
        
        db.session.commit()
        print("✓ All assignments, bids, availabilities, and preferences reset")
        
    except Exception as e:
        print(f"✗ Error resetting assignments: {e}")
        db.session.rollback()

app.cli.add_command(scheduler_cli)