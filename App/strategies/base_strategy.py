from abc import ABC, abstractmethod
from typing import List, Tuple
from App.models import Staff, Shift, ShiftAssignment

class AssignmentStrategy(ABC):
    """Abstract base class for shift assignment strategies"""
    
    @abstractmethod
    def assign_staff(self, shift: Shift, available_staff: List[Staff]) -> List[Tuple[Staff, dict]]:
        """
        Assign staff to a shift based on the strategy.
        
        Args:
            shift: The shift to assign staff to
            available_staff: List of staff members available for assignment
            
        Returns:
            List of tuples containing (Staff, assignment_info_dict)
            assignment_info_dict can contain metadata like score, reason, etc.
        """
        pass
    
    @abstractmethod
    def get_strategy_name(self) -> str:
        """Return the name of this strategy"""
        pass
    
    def filter_already_assigned(self, shift: Shift, staff_list: List[Staff]) -> List[Staff]:
        """Filter out staff who are already assigned to this shift"""
        assigned_staff_ids = {a.staff_id for a in shift.assignments if a.status == 'confirmed'}
        return [s for s in staff_list if s.id not in assigned_staff_ids]
    
    def get_assignment_info(self, staff: Staff, **kwargs) -> dict:
        """Create assignment info dictionary with metadata"""
        return {
            'staff_id': staff.id,
            'staff_name': staff.name,
            'strategy': self.get_strategy_name(),
            **kwargs
        }
