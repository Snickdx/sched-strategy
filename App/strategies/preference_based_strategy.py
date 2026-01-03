from typing import List, Tuple
from App.models import Staff, Shift, Preference
from .base_strategy import AssignmentStrategy

class PreferenceBasedStrategy(AssignmentStrategy):
    """
    Preference-Based Assignment Strategy
    Prioritizes stated preferences (days, times, locations).
    """
    
    def assign_staff(self, shift: Shift, available_staff: List[Staff]) -> List[Tuple[Staff, dict]]:
        """
        Assign staff based on their preferences.
        Staff with higher preference scores are prioritized.
        """
        # Filter out already assigned staff
        eligible_staff = self.filter_already_assigned(shift, available_staff)
        
        # Calculate preference scores for each staff member
        staff_scores = []
        for staff in eligible_staff:
            score, best_preference = self._calculate_preference_score(staff, shift)
            if score > 0:  # Only consider staff with some preference match
                staff_scores.append((staff, score, best_preference))
        
        # Sort by preference score (higher is better)
        staff_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Select top staff up to required count
        assignments = []
        required_count = shift.required_staff_count - len([a for a in shift.assignments if a.status == 'confirmed'])
        
        for staff, score, preference in staff_scores[:required_count]:
            info = self.get_assignment_info(
                staff,
                preference_score=score,
                preference_id=preference.id if preference else None,
                reason='Preference-based match'
            )
            assignments.append((staff, info))
        
        return assignments
    
    def _calculate_preference_score(self, staff: Staff, shift: Shift) -> Tuple[float, Preference]:
        """
        Calculate preference score for a staff member and shift.
        Returns tuple of (score, best_matching_preference)
        """
        if not staff.preferences:
            return (0.0, None)
        
        best_score = 0.0
        best_preference = None
        
        for preference in staff.preferences:
            score = preference.calculate_match_score(shift)
            if score > best_score:
                best_score = score
                best_preference = preference
        
        return (best_score, best_preference)
    
    def get_strategy_name(self) -> str:
        return "Preference-Based"
