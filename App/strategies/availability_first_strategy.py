from typing import List, Tuple
from App.models import Staff, Shift, Availability
from .base_strategy import AssignmentStrategy

class AvailabilityFirstStrategy(AssignmentStrategy):
    """
    Availability-First Assignment Strategy
    Only assigns from staff explicitly available for the shift.
    """
    
    def assign_staff(self, shift: Shift, available_staff: List[Staff]) -> List[Tuple[Staff, dict]]:
        """
        Assign staff based on explicit availability.
        Only staff with matching availability records are considered.
        """
        # Filter out already assigned staff
        eligible_staff = self.filter_already_assigned(shift, available_staff)
        
        # Find staff with matching availability
        matching_staff = []
        for staff in eligible_staff:
            availability = self._find_matching_availability(staff, shift)
            if availability:
                match_score = self._calculate_availability_match_score(availability, shift)
                matching_staff.append((staff, match_score, availability))
        
        # Sort by match score (higher is better)
        matching_staff.sort(key=lambda x: x[1], reverse=True)
        
        # Select top staff up to required count
        assignments = []
        required_count = shift.required_staff_count - len([a for a in shift.assignments if a.status == 'confirmed'])
        
        for staff, score, availability in matching_staff[:required_count]:
            info = self.get_assignment_info(
                staff,
                match_score=score,
                availability_id=availability.id,
                reason='Explicit availability match'
            )
            assignments.append((staff, info))
        
        return assignments
    
    def _find_matching_availability(self, staff: Staff, shift: Shift) -> Availability:
        """Find availability record that matches the shift"""
        for availability in staff.availabilities:
            if availability.matches_shift(shift):
                return availability
        return None
    
    def _calculate_availability_match_score(self, availability: Availability, shift: Shift) -> float:
        """Calculate how well the availability matches the shift"""
        score = 10.0  # Base score for having matching availability
        
        # Bonus for location match
        if availability.location and shift.location == availability.location:
            score += 5.0
        
        # Bonus for exact time match
        shift_start = shift.start_time.time()
        shift_end = shift.end_time.time()
        if shift_start == availability.start_time and shift_end == availability.end_time:
            score += 5.0
        
        return score
    
    def get_strategy_name(self) -> str:
        return "Availability-First"
