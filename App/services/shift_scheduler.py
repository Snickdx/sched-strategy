"""
Shift Scheduler Context class that uses the Strategy pattern
"""
from typing import List, Optional
from App.models import Staff, Shift, ShiftAssignment
from App.database import db
from App.strategies import (
    AssignmentStrategy,
    AvailabilityFirstStrategy,
    PreferenceBasedStrategy,
    OptInBiddingStrategy
)

class ShiftScheduler:
    """
    Context class that uses different assignment strategies.
    This implements the Strategy pattern for shift scheduling.
    """
    
    # Available strategies
    STRATEGIES = {
        'availability_first': AvailabilityFirstStrategy,
        'preference_based': PreferenceBasedStrategy,
        'opt_in_bidding': OptInBiddingStrategy
    }
    
    def __init__(self, strategy: Optional[AssignmentStrategy] = None):
        """
        Initialize scheduler with a strategy.
        If no strategy provided, defaults to AvailabilityFirstStrategy.
        """
        self._strategy = strategy or AvailabilityFirstStrategy()
    
    def set_strategy(self, strategy: AssignmentStrategy):
        """Set the assignment strategy to use"""
        self._strategy = strategy
    
    def set_strategy_by_name(self, strategy_name: str):
        """Set strategy by name"""
        if strategy_name not in self.STRATEGIES:
            raise ValueError(f"Unknown strategy: {strategy_name}. Available: {list(self.STRATEGIES.keys())}")
        self._strategy = self.STRATEGIES[strategy_name]()
    
    def get_current_strategy(self) -> AssignmentStrategy:
        """Get the current strategy"""
        return self._strategy
    
    def assign_shift(self, shift: Shift, available_staff: Optional[List[Staff]] = None) -> List[ShiftAssignment]:
        """
        Assign staff to a shift using the current strategy.
        
        Args:
            shift: The shift to assign staff to
            available_staff: Optional list of staff. If None, uses all staff.
            
        Returns:
            List of created ShiftAssignment objects
        """
        if available_staff is None:
            available_staff = Staff.query.all()
        
        # Use strategy to determine assignments
        assignments = self._strategy.assign_staff(shift, available_staff)
        
        # Create ShiftAssignment records
        created_assignments = []
        for staff, assignment_info in assignments:
            assignment = ShiftAssignment(
                staff_id=staff.id,
                shift_id=shift.id,
                assigned_by_strategy=self._strategy.get_strategy_name()
            )
            assignment.status = 'confirmed'
            db.session.add(assignment)
            created_assignments.append(assignment)
        
        # Update shift status if fully staffed
        if shift.is_fully_staffed():
            shift.status = 'assigned'
        
        db.session.commit()
        return created_assignments
    
    def get_available_strategies(self) -> List[str]:
        """Get list of available strategy names"""
        return list(self.STRATEGIES.keys())
    
    def get_strategy_options(self, strategy_name: str) -> dict:
        """
        Get options/configurations available for a specific strategy.
        This allows each strategy to expose its configuration options.
        """
        if strategy_name not in self.STRATEGIES:
            return {}
        
        strategy_class = self.STRATEGIES[strategy_name]
        
        # Define options for each strategy
        options_map = {
            'availability_first': {
                'description': 'Only assigns from staff explicitly available for the shift',
                'options': {
                    'require_location_match': {
                        'type': 'boolean',
                        'default': False,
                        'description': 'Require location match in availability'
                    },
                    'strict_time_match': {
                        'type': 'boolean',
                        'default': False,
                        'description': 'Require exact time match'
                    }
                }
            },
            'preference_based': {
                'description': 'Prioritizes stated preferences (days, times, locations)',
                'options': {
                    'min_preference_score': {
                        'type': 'number',
                        'default': 0,
                        'description': 'Minimum preference score required'
                    },
                    'weight_priority': {
                        'type': 'boolean',
                        'default': True,
                        'description': 'Weight scores by preference priority'
                    }
                }
            },
            'opt_in_bidding': {
                'description': 'Staff volunteer or bid for shifts; system resolves conflicts',
                'options': {
                    'resolve_conflicts_automatically': {
                        'type': 'boolean',
                        'default': True,
                        'description': 'Automatically resolve bid conflicts'
                    },
                    'min_bid_amount': {
                        'type': 'number',
                        'default': 0,
                        'description': 'Minimum bid amount required'
                    }
                }
            }
        }
        
        return options_map.get(strategy_name, {})
