# Shift Scheduling System - Strategy Pattern Implementation

A Flask-based shift scheduling system that demonstrates the **Strategy Pattern** design pattern. The system generates 5-day staff rosters using different assignment strategies that can be switched at runtime via CLI.

## Features

- 🎯 **Three Assignment Strategies**
  - Availability-First: Assigns based on explicit staff availability
  - Preference-Based: Assigns based on staff preferences with priority scoring
  - Opt-In Bidding: Assigns based on competitive bidding system

- 📅 **5-Day Roster Generation**
  - Automatically creates shifts for a work week
  - Multiple shifts per day (Morning, Afternoon, Night)
  - Configurable staff requirements per shift

- 💻 **Complete CLI Interface**
  - No coding required to test different strategies
  - JSON-based input for easy scenario creation
  - Formatted roster output

## Complete Class Diagram

This diagram shows all classes in the system, distinguishing between **SQLAlchemy Models** (persisted to database) and **Runtime-only Classes** (strategy implementations).

```mermaid
classDiagram
    %% ========================================
    %% SQLALCHEMY MODELS (Persisted)
    %% ========================================
    
    class User {
        <<db.Model>>
        +int id
        +string username
        +string password
        +check_password()
        +get_json()
    }
    
    class Staff {
        <<db.Model>>
        +int id
        +int user_id
        +string name
        +string email
        +datetime created_at
        +get_json()
    }
    
    class Availability {
        <<db.Model>>
        +int id
        +int staff_id
        +int day_of_week
        +time start_time
        +time end_time
        +string location
        +datetime created_at
        +matches_shift(shift)
    }
    
    class Preference {
        <<db.Model>>
        +int id
        +int staff_id
        +string preferred_days
        +string preferred_locations
        +time preferred_start_time
        +time preferred_end_time
        +int priority_level
        +datetime created_at
        +calculate_match_score(shift)
    }
    
    class Bid {
        <<db.Model>>
        +int id
        +int staff_id
        +int shift_id
        +float bid_amount
        +string notes
        +string status
        +datetime created_at
        +get_json()
    }
    
    class Shift {
        <<db.Model>>
        +int id
        +string title
        +string location
        +datetime start_time
        +datetime end_time
        +int required_staff_count
        +string status
        +datetime created_at
        +get_json()
        +is_fully_staffed()
    }
    
    class ShiftAssignment {
        <<db.Model>>
        +int id
        +int staff_id
        +int shift_id
        +string status
        +string assigned_by_strategy
        +datetime assigned_at
        +get_json()
    }
    
    %% ========================================
    %% RUNTIME-ONLY CLASSES (Not Persisted)
    %% ========================================
    
    class AssignmentStrategy {
        <<Abstract>>
        <<Runtime-only>>
        +assign_staff(shift, staff) List~Tuple~
        +get_strategy_name() string
        +filter_already_assigned(shift, staff)
        +get_assignment_info(staff)
    }
    
    class AvailabilityFirstStrategy {
        <<Runtime-only>>
        +assign_staff(shift, staff)
        +get_strategy_name()
        -_find_matching_availability(staff, shift)
        -_calculate_availability_match_score(avail, shift)
    }
    
    class PreferenceBasedStrategy {
        <<Runtime-only>>
        +assign_staff(shift, staff)
        +get_strategy_name()
        -_calculate_preference_score(staff, shift)
    }
    
    class OptInBiddingStrategy {
        <<Runtime-only>>
        +assign_staff(shift, staff)
        +get_strategy_name()
        +resolve_conflicts(shift)
    }
    
    class ShiftScheduler {
        <<Runtime-only>>
        -AssignmentStrategy _strategy
        -dict STRATEGIES
        +set_strategy(strategy)
        +set_strategy_by_name(name)
        +assign_shift(shift, staff) List~ShiftAssignment~
        +get_available_strategies()
    }
    
    %% ========================================
    %% RELATIONSHIPS - Persisted Models
    %% ========================================
    
    User "1" -- "1" Staff : has
    Staff "1" -- "0..*" Availability : has
    Staff "1" -- "0..*" Preference : has
    Staff "1" -- "0..*" Bid : creates
    Staff "1" -- "0..*" ShiftAssignment : assigned to
    Shift "1" -- "0..*" Bid : receives
    Shift "1" -- "0..*" ShiftAssignment : has
    
    %% ========================================
    %% RELATIONSHIPS - Strategy Pattern
    %% ========================================
    
    AssignmentStrategy <|-- AvailabilityFirstStrategy : implements
    AssignmentStrategy <|-- PreferenceBasedStrategy : implements
    AssignmentStrategy <|-- OptInBiddingStrategy : implements
    
    ShiftScheduler o-- AssignmentStrategy : uses
    
    %% ========================================
    %% RELATIONSHIPS - Runtime reads Models
    %% ========================================
    
    AvailabilityFirstStrategy ..> Availability : reads
    PreferenceBasedStrategy ..> Preference : reads
    OptInBiddingStrategy ..> Bid : reads
    
    ShiftScheduler ..> ShiftAssignment : creates
    
    %% ========================================
    %% NOTES
    %% ========================================
    
    note for User "Persisted - SQLAlchemy Model"
    note for Staff "Persisted - SQLAlchemy Model"
    note for Availability "Persisted - Used by AvailabilityFirstStrategy"
    note for Preference "Persisted - Used by PreferenceBasedStrategy"
    note for Bid "Persisted - Used by OptInBiddingStrategy"
    note for Shift "Persisted - SQLAlchemy Model"
    note for ShiftAssignment "Persisted - Created by strategies"
    note for AssignmentStrategy "Runtime-only - Strategy Interface"
    note for ShiftScheduler "Runtime-only - Context Class"
```

### Model vs Runtime Distinction

**SQLAlchemy Models (Persisted)**
- Inherit from `db.Model`
- Stored in database
- Survive application restarts
- Data: User, Staff, Shift, Availability, Preference, Bid, ShiftAssignment

**Runtime-only Classes**
- Strategy implementations
- Exist only during execution
- Operate on persisted data
- Classes: AssignmentStrategy, AvailabilityFirstStrategy, PreferenceBasedStrategy, OptInBiddingStrategy, ShiftScheduler

## Installation

### Dependencies
* Python 3.x
* pip3
* Packages listed in requirements.txt

### Installing Dependencies
```bash
pip install -r requirements.txt
```

### Initialize Database and Load Sample Data
The `init` command automatically creates the database and loads all sample data (staff, shifts, availabilities, preferences, and bids):

```bash
flask init
```

This will:
- Create the database schema
- Load 5 sample staff members
- Load 3 sample shifts
- Load availability records for all strategies
- Load preference records for all strategies
- Load bid records for all strategies

## CLI Commands

### 1. Generate a 5-Day Roster

Generate a complete 5-day roster using any strategy:

```bash
flask schedule generate-roster <strategy>
```

**Strategies:**
- `availability_first`
- `preference_based`
- `opt_in_bidding`

**Options:**
- `--start-date YYYY-MM-DD` - Specify start date (defaults to next Monday)

**Example:**
```bash
flask schedule generate-roster availability_first
flask schedule generate-roster preference_based --start-date 2026-01-13
```

### 2. View Current Roster

Display the roster in a formatted table:

```bash
flask schedule view-roster
```

### 3. List Available Strategies

See all available assignment strategies:

```bash
flask schedule list-strategies
```

### 4. Reset Data

Clear all assignments and strategy data:

```bash
flask schedule reset
```

## Quick Start

### Generate Your First Roster

```bash
# 1. Initialize database and load all sample data
flask init

# 2. Generate 5-day roster with any strategy
flask schedule generate-roster availability_first

# 3. View the roster
flask schedule view-roster
```

That's it! The `init` command loads everything you need.

### Compare Strategies

Try all three strategies on the same data:

```bash
# Initialize (loads all data for all strategies)
flask init

# Try Availability-First
flask schedule generate-roster availability_first
flask schedule view-roster

# Reset and try Preference-Based
flask schedule reset
flask init
flask schedule generate-roster preference_based
flask schedule view-roster

# Reset and try Opt-In Bidding
flask schedule reset
flask init
flask schedule generate-roster opt_in_bidding
flask schedule view-roster
```

## Input Data Files

All input files are in JSON format in the `data/` directory and are automatically loaded by `flask init`.

### Staff File (`data/staff.json`)

```json
[
  {
    "name": "Alice Johnson",
    "email": "alice@example.com",
    "username": "alice",
    "password": "alice123"
  }
]
```

### Shifts File (`data/shifts.json`)

```json
[
  {
    "title": "Morning Shift",
    "location": "Main Office",
    "start_time": "2026-01-10 08:00:00",
    "end_time": "2026-01-10 16:00:00",
    "required_staff_count": 3
  }
]
```

### Strategy Input Files

#### Availability-First (`data/availability_first_input.json`)

```json
{
  "strategy": "availability_first",
  "availabilities": [
    {
      "staff_email": "alice@example.com",
      "day_of_week": "Friday",
      "start_time": "08:00:00",
      "end_time": "16:00:00",
      "location": "Main Office"
    }
  ]
}
```

**How it works:**
- Only assigns staff who have matching availability records
- Scores based on time/location match
- Best for strict availability requirements

#### Preference-Based (`data/preference_based_input.json`)

```json
{
  "strategy": "preference_based",
  "preferences": [
    {
      "staff_email": "alice@example.com",
      "preferred_days": ["Monday", "Friday"],
      "preferred_locations": ["Main Office"],
      "preferred_start_time": "08:00:00",
      "preferred_end_time": "16:00:00",
      "priority_level": 5
    }
  ]
}
```

**How it works:**
- Calculates match score for each staff-shift combination
- Score: day match (+10), location match (+10), time match (+10)
- Final score = base score × priority_level
- Best for maximizing staff satisfaction

#### Opt-In Bidding (`data/opt_in_bidding_input.json`)

```json
{
  "strategy": "opt_in_bidding",
  "bids": [
    {
      "staff_email": "alice@example.com",
      "shift_title": "Morning Shift",
      "bid_amount": 50.00,
      "notes": "Prefer morning shifts"
    }
  ]
}
```

**How it works:**
- Sorts bids by amount (highest first)
- Ties broken by timestamp
- Top bidders get assigned
- Best for market-based allocation

## Example Output

### Roster Generation

```
================================================================================
5-DAY ROSTER GENERATION
Strategy: Availability-First
================================================================================

Roster Period: 2026-01-13 to 2026-01-17

────────────────────────────────────────────────────────────────────────────────
Monday, January 13, 2026
────────────────────────────────────────────────────────────────────────────────

  Morning Shift (Main Office)
  Time: 08:00 - 16:00
  Required: 2 staff
  Assigned:
    ✓ Alice Johnson
    ✓ Bob Smith

  Afternoon Shift (Main Office)
  Time: 16:00 - 23:00
  Required: 2 staff
  Assigned:
    ✓ Carol Williams
    ✓ David Brown

  Night Shift (Main Office)
  Time: 23:00 - 07:00
  Required: 1 staff
  Assigned:
    ✓ Eve Davis

────────────────────────────────────────────────────────────────────────────────

================================================================================
ROSTER SUMMARY
================================================================================
Total Shifts Created: 15
Total Assignments Made: 25
Strategy Used: Availability-First

────────────────────────────────────────────────────────────────────────────────
STAFF WORKLOAD
────────────────────────────────────────────────────────────────────────────────
Alice Johnson: 5 shifts
Bob Smith: 5 shifts
Carol Williams: 5 shifts
David Brown: 5 shifts
Eve Davis: 5 shifts

✓ 5-day roster generated successfully!
```

### Roster View

```
====================================================================================================
CURRENT ROSTER
====================================================================================================

Monday, January 13, 2026
────────────────────────────────────────────────────────────────────────────────────────────────────
Shift                Location        Time                 Required   Assigned Staff
────────────────────────────────────────────────────────────────────────────────────────────────────
Morning Shift        Main Office     08:00-16:00          2          Alice Johnson, Bob Smith
Afternoon Shift      Main Office     16:00-23:00          2          Carol Williams, David Brown
Night Shift          Main Office     23:00-07:00          1          Eve Davis

====================================================================================================
```

## Data Models

### Core Models
- **Staff**: Staff members who can be assigned to shifts
- **Shift**: Work shifts that need staffing
- **ShiftAssignment**: Links staff to shifts, tracks which strategy was used

### Strategy-Specific Models
- **Availability**: Used by Availability-First strategy
- **Preference**: Used by Preference-Based strategy
- **Bid**: Used by Opt-In Bidding strategy

## Extending the System

### Adding a New Strategy

1. Create new strategy file in `App/strategies/`:

```python
from .base_strategy import AssignmentStrategy

class MyCustomStrategy(AssignmentStrategy):
    def assign_staff(self, shift, available_staff):
        # Your custom logic here
        return assignments
    
    def get_strategy_name(self):
        return "My Custom Strategy"
```

2. Register in `ShiftScheduler.STRATEGIES`:

```python
STRATEGIES = {
    'availability_first': AvailabilityFirstStrategy,
    'preference_based': PreferenceBasedStrategy,
    'opt_in_bidding': OptInBiddingStrategy,
    'my_custom': MyCustomStrategy,  # Add here
}
```

3. Create input data file: `data/my_custom_input.json`

4. Use via CLI:

```bash
flask schedule generate-roster my_custom
```

## How the Strategy Pattern Works

1. **Multiple Algorithms**: Three different approaches to shift assignment
2. **Common Interface**: All strategies implement `AssignmentStrategy`
3. **Runtime Selection**: Choose strategy via CLI without code changes
4. **Encapsulation**: Each strategy's logic is self-contained
5. **Interchangeable**: Swap strategies without changing client code

## CLI Design: Strategy Pattern vs Traditional Approach

This section demonstrates how the Strategy Pattern makes the CLI cleaner and more extensible compared to a traditional approach.

### Traditional Approach (Without Strategy Pattern)

In a traditional implementation, all assignment logic is embedded in CLI command with if/elif chains:

#### CLI Command (Traditional)
```python
@scheduler_cli.command("generate-roster")
@click.argument("strategy")
def generate_roster_traditional(strategy):
    """Traditional approach - all logic in one massive command"""
    
    all_staff = Staff.query.all()
    shifts = create_shifts_for_week()  # Create shifts
    
    # PROBLEM: Large if/elif chain that grows with each new strategy
    if strategy == "availability_first":
        # 50+ lines of availability matching logic inline
        for shift in shifts:
            staff_scores = []
            for staff in all_staff:
                for availability in staff.availabilities:
                    if availability.matches_shift(shift):
                        score = 10.0
                        if availability.location == shift.location:
                            score += 5.0
                        shift_start = shift.start_time.time()
                        shift_end = shift.end_time.time()
                        if shift_start == availability.start_time:
                            score += 5.0
                        # More complex scoring...
                        staff_scores.append((staff, score, availability))
            
            # Sort and assign
            staff_scores.sort(key=lambda x: x[1], reverse=True)
            for staff, score, avail in staff_scores[:shift.required_staff_count]:
                assignment = ShiftAssignment(
                    staff_id=staff.id,
                    shift_id=shift.id,
                    assigned_by_strategy='availability_first'
                )
                db.session.add(assignment)
                print(f"  Assigned {staff.name}")
        
        db.session.commit()
        print(f"Strategy: Availability-First")
        
    elif strategy == "preference_based":
        # Another 50+ lines of preference logic inline
        for shift in shifts:
            staff_scores = []
            for staff in all_staff:
                best_score = 0
                for preference in staff.preferences:
                    score = 0
                    # Complex day matching
                    if preference.day_of_week == shift.start_time.weekday():
                        score += 10
                    # Location matching
                    if preference.location == shift.location:
                        score += 10
                    # Time matching
                    shift_start = shift.start_time.time()
                    if shift_start >= preference.start_time:
                        score += 10
                    # Priority multiplier
                    score *= preference.priority
                    if score > best_score:
                        best_score = score
                
                if best_score > 0:
                    staff_scores.append((staff, best_score))
            
            # Sort and assign
            staff_scores.sort(key=lambda x: x[1], reverse=True)
            for staff, score in staff_scores[:shift.required_staff_count]:
                assignment = ShiftAssignment(
                    staff_id=staff.id,
                    shift_id=shift.id,
                    assigned_by_strategy='preference_based'
                )
                db.session.add(assignment)
                print(f"  Assigned {staff.name}")
        
        db.session.commit()
        print(f"Strategy: Preference-Based")
        
    elif strategy == "opt_in_bidding":
        # Yet another 50+ lines for bidding logic
        for shift in shifts:
            bids = Bid.query.filter_by(shift_id=shift.id, status='pending').all()
            # Sort by bid amount descending
            bids.sort(key=lambda b: (-b.bid_amount, b.created_at))
            
            assigned = []
            for bid in bids[:shift.required_staff_count]:
                staff = Staff.query.get(bid.staff_id)
                assignment = ShiftAssignment(
                    staff_id=staff.id,
                    shift_id=shift.id,
                    assigned_by_strategy='opt_in_bidding'
                )
                db.session.add(assignment)
                assigned.append(staff.name)
                print(f"  Assigned {staff.name} (bid: ${bid.bid_amount})")
        
        db.session.commit()
        print(f"Strategy: Opt-In/Bidding")
    
    else:
        print(f"✗ Error: Unknown strategy '{strategy}'")
        print("Available: availability_first, preference_based, opt_in_bidding")
        return
```

**Problems with Traditional Approach:**
- ❌ **Violates Open/Closed Principle**: Must modify this function to add new strategies
- ❌ **Poor Maintainability**: 150+ line command with multiple responsibilities
- ❌ **Hard to Test**: Must test entire command for each strategy
- ❌ **Tight Coupling**: CLI knows all strategy implementation details
- ❌ **Code Duplication**: Similar sorting/selection logic repeated 3 times
- ❌ **Risk of Bugs**: Modifying one strategy can break others
- ❌ **Hard to Maintain**: All strategies mixed in one giant function

### Strategy Pattern Approach

With the Strategy Pattern, the CLI command is clean and extensible:

#### CLI Command (Strategy Pattern)
```python
@scheduler_cli.command("generate-roster")
@click.argument("strategy", type=click.Choice(['availability_first', 'preference_based', 'opt_in_bidding']))
@click.option("--start-date", help="Start date (YYYY-MM-DD)")
def generate_roster_with_strategy(strategy, start_date):
    """Strategy Pattern - clean and extensible"""
    
    all_staff = Staff.query.all()
    shifts = create_shifts_for_week(start_date)
    
    # Create scheduler and set strategy dynamically
    scheduler = ShiftScheduler()
    scheduler.set_strategy_by_name(strategy)
    
    print(f"Strategy: {scheduler.get_current_strategy().get_strategy_name()}")
    
    # Single method call for each shift - strategy handles all logic
    for shift in shifts:
        assignments = scheduler.assign_shift(shift, all_staff)
        
        for assignment in assignments:
            staff = Staff.query.get(assignment.staff_id)
            print(f"  Assigned {staff.name}")
    
    print(f"✓ Roster generated using {scheduler.get_current_strategy().get_strategy_name()}")
```

**Benefits of Strategy Pattern:**
- ✅ **Follows Open/Closed Principle**: Add new strategies without touching this code
- ✅ **Single Responsibility**: CLI only handles user interaction
- ✅ **Easy to Test**: Each strategy tested independently
- ✅ **Loose Coupling**: CLI doesn't know strategy details
- ✅ **No Code Duplication**: Common logic in base class
- ✅ **Safe Extensions**: New strategies can't break existing ones
- ✅ **15 lines instead of 150+**: Much more maintainable

#### Supporting Commands

**List Available Strategies (Dynamic Discovery)**
```python
@scheduler_cli.command("list-strategies")
def list_strategies_command():
    """Automatically lists all available strategies"""
    scheduler = ShiftScheduler()
    strategies = scheduler.get_available_strategies()
    
    print("Available Scheduling Strategies:")
    print("=" * 50)
    for strategy_name in strategies:
        scheduler.set_strategy_by_name(strategy_name)
        strategy = scheduler.get_current_strategy()
        print(f"  • {strategy.get_strategy_name()}")
        print(f"    Command: {strategy_name}")
```

**Output:**
```
Available Scheduling Strategies:
==================================================
  • Availability-First
    Command: availability_first
  • Preference-Based
    Command: preference_based
  • Opt-In/Bidding
    Command: opt_in_bidding
```

### Comparison: Adding a New Strategy

#### Traditional Approach
```python
# Must modify the main CLI command function (line 150+)
def generate_roster_traditional(strategy):
    # ... existing if/elif chain (100+ lines) ...
    
    elif strategy == "seniority_based":  # NEW - modify here
        # Add 50+ more lines of logic inline
        for shift in shifts:
            staff_scores = []
            for staff in all_staff:
                # Calculate seniority score
                years = (datetime.now() - staff.created_at).days / 365
                staff_scores.append((staff, years))
            
            staff_scores.sort(key=lambda x: x[1], reverse=True)
            
            for staff, score in staff_scores[:shift.required_staff_count]:
                assignment = ShiftAssignment(
                    staff_id=staff.id,
                    shift_id=shift.id,
                    assigned_by_strategy='seniority_based'
                )
                db.session.add(assignment)
                print(f"  Assigned {staff.name} (seniority: {score:.1f} years)")
        
        db.session.commit()
        print(f"Strategy: Seniority-Based")
    
    # Risk: Function now 200+ lines, hard to maintain
    # Risk: Might accidentally break other strategies
    # Must manually update help text
    # Must update error message with new strategy name
```

#### Strategy Pattern Approach
```python
# 1. Create new strategy class in separate file
class SeniorityBasedStrategy(AssignmentStrategy):
    """New strategy - completely isolated"""
    
    def assign_staff(self, shift, available_staff):
        staff_scores = []
        for staff in available_staff:
            years = (datetime.utcnow() - staff.created_at).days / 365
            staff_scores.append((staff, years))
        
        staff_scores.sort(key=lambda x: x[1], reverse=True)
        
        assignments = []
        for staff, score in staff_scores[:shift.required_staff_count]:
            info = self.get_assignment_info(
                staff,
                seniority_years=score,
                reason='Seniority-based assignment'
            )
            assignments.append((staff, info))
        
        return assignments
    
    def get_strategy_name(self):
        return "Seniority-Based"

# 2. Register in ShiftScheduler.STRATEGIES (one line)
ShiftScheduler.STRATEGIES['seniority_based'] = SeniorityBasedStrategy

# 3. Done! Automatically available via CLI
# - No CLI command changes needed
# - No risk to existing strategies
# - `flask schedule list-strategies` automatically includes it
# - `flask schedule generate-roster seniority_based` works immediately
# - Click's Choice() validation automatically updated
```

### Code Comparison Table

| Aspect | Traditional CLI | Strategy Pattern CLI |
|--------|----------------|---------------------|
| **Command Size** | 150+ lines, growing | 15 lines, constant |
| **Add New Strategy** | Modify command code | Create new class file |
| **Lines Changed** | 50+ lines in command | 0 lines in existing code |
| **Total Code Lines** | All strategies in one place (200+) | Each strategy separate (30-50 each) |
| **Testing** | Test entire command | Test strategy independently |
| **Bug Risk** | High - can break other strategies | Low - isolated changes |
| **Help Text** | Manual updates needed | Auto-updated via Click |
| **Code Location** | Mixed in one function | Separate, organized files |
| **Extensibility** | Hard - violates Open/Closed | Easy - follows Open/Closed |
| **Maintainability** | Poor - monolithic function | Excellent - small, focused classes |

### Real-World Usage

**User Command:**
```bash
flask schedule generate-roster preference_based
```

**What Happens:**

**Traditional Approach:**
1. CLI receives command
2. Enters massive if/elif chain
3. Finds `preference_based` branch at line 80
4. Executes 50+ lines of preference logic inline
5. Prints results

**Strategy Pattern:**
1. CLI receives command
2. Creates `ShiftScheduler()`
3. Calls `set_strategy_by_name('preference_based')`
4. Calls `scheduler.assign_shift()` for each shift
5. Strategy executes its logic
6. Prints results

**Result:** Same functionality, but Strategy Pattern is:
- **10x smaller** (15 lines vs 150+)
- **Safer** (isolated changes)
- **Easier to extend** (no code modification)
- **Better tested** (unit tests per strategy)

## Project Structure

```
sched-strategy/
├── wsgi.py                          # CLI commands (Client)
├── App/
│   ├── services/
│   │   └── shift_scheduler.py       # Context class
│   ├── strategies/
│   │   ├── base_strategy.py         # Strategy interface
│   │   ├── availability_first_strategy.py
│   │   ├── preference_based_strategy.py
│   │   └── opt_in_bidding_strategy.py
│   └── models/
│       ├── staff.py
│       ├── shift.py
│       ├── shift_assignment.py
│       ├── availability.py
│       ├── preference.py
│       └── bid.py
└── data/
    ├── staff.json
    ├── shifts.json
    ├── availability_first_input.json
    ├── preference_based_input.json
    └── opt_in_bidding_input.json
```

## Benefits

1. **Flexibility**: Easy to switch between assignment strategies
2. **Extensibility**: Add new strategies without modifying existing code
3. **Testability**: Each strategy can be tested independently
4. **Maintainability**: Clear separation of concerns
5. **Usability**: Simple CLI interface for demonstration
6. **Real-world Ready**: Proper data models and database persistence

## Configuration

Configuration is managed via `App/default_config.py`:

```python
SQLALCHEMY_DATABASE_URI = "sqlite:///temp-database.db"
SECRET_KEY = "secret key"
ENV = "DEVELOPMENT"
```

## License

ISC License - See LICENSE file for details.
