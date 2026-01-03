# Data Files Documentation

This directory contains sample data files and input templates for the shift scheduling system.

## Base Data Files

### staff.json
Sample staff members to be loaded into the system.

**Format:**
```json
[
  {
    "name": "Full Name",
    "email": "email@example.com",
    "username": "username",
    "password": "password"
  }
]
```

**Fields:**
- `name` (string, required): Staff member's full name
- `email` (string, required): Unique email address
- `username` (string, required): Login username
- `password` (string, required): Password (for demo purposes)

**Example:**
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

---

### shifts.json
Shifts that need to be staffed.

**Format:**
```json
[
  {
    "title": "Shift Name",
    "location": "Location Name",
    "start_time": "YYYY-MM-DD HH:MM:SS",
    "end_time": "YYYY-MM-DD HH:MM:SS",
    "required_staff_count": 3
  }
]
```

**Fields:**
- `title` (string, required): Descriptive name for the shift
- `location` (string, required): Where the shift takes place
- `start_time` (datetime string, required): When shift starts
- `end_time` (datetime string, required): When shift ends
- `required_staff_count` (integer, required): Number of staff needed

**Example:**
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

---

## Strategy-Specific Input Files

### availability_first_input.json
Used by the **Availability-First Strategy**

**Format:**
```json
{
  "strategy": "availability_first",
  "description": "Description of this strategy",
  "availabilities": [
    {
      "staff_email": "email@example.com",
      "day_of_week": "Monday|Tuesday|...|Sunday",
      "start_time": "HH:MM:SS",
      "end_time": "HH:MM:SS",
      "location": "Location Name"
    }
  ]
}
```

**Fields:**
- `strategy` (string): Must be "availability_first"
- `description` (string): Human-readable description
- `availabilities` (array): List of availability records
  - `staff_email` (string, required): Email of staff member
  - `day_of_week` (string, required): Day name (Monday-Sunday)
  - `start_time` (time string, required): Available from this time
  - `end_time` (time string, required): Available until this time
  - `location` (string, optional): Preferred location

**How it works:**
- Only staff with matching availability records are considered
- System matches shift day, time, and location with availabilities
- Higher match scores prioritize better fits

**Example:**
```json
{
  "strategy": "availability_first",
  "description": "Assign shifts based on explicit staff availability",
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

---

### preference_based_input.json
Used by the **Preference-Based Strategy**

**Format:**
```json
{
  "strategy": "preference_based",
  "description": "Description of this strategy",
  "preferences": [
    {
      "staff_email": "email@example.com",
      "preferred_days": ["Monday", "Friday"],
      "preferred_locations": ["Main Office", "Branch"],
      "preferred_start_time": "HH:MM:SS",
      "preferred_end_time": "HH:MM:SS",
      "priority_level": 5
    }
  ]
}
```

**Fields:**
- `strategy` (string): Must be "preference_based"
- `description` (string): Human-readable description
- `preferences` (array): List of preference records
  - `staff_email` (string, required): Email of staff member
  - `preferred_days` (array of strings, required): List of preferred day names
  - `preferred_locations` (array of strings, required): List of preferred locations
  - `preferred_start_time` (time string, required): Preferred start time
  - `preferred_end_time` (time string, required): Preferred end time
  - `priority_level` (integer, 1-5): How strong the preference (5 = highest)

**How it works:**
- Calculates match score based on how well shift fits preferences
- Accounts for day, time, and location matches
- Multiplies base score by priority level
- Assigns staff with highest preference scores first

**Scoring:**
- Day match: +10 points (per matching day)
- Location match: +10 points
- Exact time match: +10 points, partial overlap: +5 points
- Final score = base score × priority_level

**Example:**
```json
{
  "strategy": "preference_based",
  "description": "Assign shifts based on staff preferences",
  "preferences": [
    {
      "staff_email": "alice@example.com",
      "preferred_days": ["Monday", "Tuesday", "Friday"],
      "preferred_locations": ["Main Office"],
      "preferred_start_time": "08:00:00",
      "preferred_end_time": "16:00:00",
      "priority_level": 5
    }
  ]
}
```

---

### opt_in_bidding_input.json
Used by the **Opt-In Bidding Strategy**

**Format:**
```json
{
  "strategy": "opt_in_bidding",
  "description": "Description of this strategy",
  "bids": [
    {
      "staff_email": "email@example.com",
      "shift_title": "Shift Name",
      "bid_amount": 75.00,
      "notes": "Optional notes"
    }
  ]
}
```

**Fields:**
- `strategy` (string): Must be "opt_in_bidding"
- `description` (string): Human-readable description
- `bids` (array): List of bid records
  - `staff_email` (string, required): Email of staff member
  - `shift_title` (string, required): Title of shift being bid on
  - `bid_amount` (float, required): Bid amount (higher = more likely to win)
  - `notes` (string, optional): Additional notes from staff

**How it works:**
- Staff submit bids for shifts they want
- System sorts by bid amount (highest first)
- If tied, earlier bids win
- Top bidders up to required_staff_count get assigned

**Example:**
```json
{
  "strategy": "opt_in_bidding",
  "description": "Staff bid on shifts with bid amounts",
  "bids": [
    {
      "staff_email": "alice@example.com",
      "shift_title": "Morning Shift",
      "bid_amount": 50.00,
      "notes": "Prefer morning shifts"
    },
    {
      "staff_email": "bob@example.com",
      "shift_title": "Morning Shift",
      "bid_amount": 75.00,
      "notes": "Want to work mornings"
    }
  ]
}
```

In this example, Bob would be assigned before Alice because of the higher bid.

---

## Usage Workflow

1. **Create base data:**
   ```bash
   # Edit staff.json and shifts.json with your data
   flask schedule load-data
   ```

2. **Choose a strategy and create input file:**
   ```bash
   # Edit the appropriate *_input.json file
   flask schedule load-strategy-data data/availability_first_input.json
   # OR
   flask schedule load-strategy-data data/preference_based_input.json
   # OR
   flask schedule load-strategy-data data/opt_in_bidding_input.json
   ```

3. **Run the assignment:**
   ```bash
   flask schedule assign availability_first
   # OR
   flask schedule assign preference_based
   # OR
   flask schedule assign opt_in_bidding
   ```

## Tips for Creating Custom Data

### Day Names
Must be one of: `Monday`, `Tuesday`, `Wednesday`, `Thursday`, `Friday`, `Saturday`, `Sunday`

### Time Format
- Use 24-hour format: `HH:MM:SS`
- Examples: `08:00:00`, `16:30:00`, `23:59:59`

### DateTime Format
- Format: `YYYY-MM-DD HH:MM:SS`
- Example: `2026-01-10 08:00:00`

### Finding the Right Day
The sample shifts are on:
- January 10, 2026 = Friday
- January 11, 2026 = Saturday

Make sure your availability/preference day names match!

### Email Matching
The `staff_email` in strategy input files MUST match an email in `staff.json`

### Shift Title Matching (Bidding Only)
The `shift_title` in bid files MUST match a title in `shifts.json`

## Sample Data Scenarios

The provided sample files demonstrate:

1. **Availability-First:** Staff mark specific days/times they're available
2. **Preference-Based:** Staff indicate preferences with varying priorities
3. **Opt-In Bidding:** Multiple staff compete for the same shifts with bids

Each scenario uses the same 5 staff members and 3 shifts but assigns them differently based on the strategy!
