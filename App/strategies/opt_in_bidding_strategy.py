from typing import List, Tuple
from App.models import Staff, Shift, Bid
from .base_strategy import AssignmentStrategy

class OptInBiddingStrategy(AssignmentStrategy):
    """
    Opt-In / Bidding System Strategy
    Staff volunteer or bid for shifts; system resolves conflicts.
    """
    
    def assign_staff(self, shift: Shift, available_staff: List[Staff]) -> List[Tuple[Staff, dict]]:
        """
        Assign staff based on bids.
        Staff with higher bids are prioritized.
        Conflicts are resolved by bid amount (or first-come if equal).
        """
        # Filter out already assigned staff
        eligible_staff = self.filter_already_assigned(shift, available_staff)
        
        # Get all bids for this shift
        bids = [bid for bid in shift.bids if bid.status == 'pending']
        
        # Filter bids to only include eligible staff
        eligible_bids = [bid for bid in bids if bid.staff_id in [s.id for s in eligible_staff]]
        
        # Create staff lookup
        staff_dict = {s.id: s for s in eligible_staff}
        
        # Sort bids by amount (descending), then by creation time (ascending)
        eligible_bids.sort(key=lambda b: (-b.bid_amount, b.created_at))
        
        # Select top bids up to required count
        assignments = []
        required_count = shift.required_staff_count - len([a for a in shift.assignments if a.status == 'confirmed'])
        
        for bid in eligible_bids[:required_count]:
            staff = staff_dict[bid.staff_id]
            info = self.get_assignment_info(
                staff,
                bid_id=bid.id,
                bid_amount=bid.bid_amount,
                reason='Opt-in bid selected'
            )
            assignments.append((staff, info))
        
        return assignments
    
    def resolve_conflicts(self, shift: Shift) -> List[Tuple[Staff, dict]]:
        """
        Resolve conflicts when multiple staff bid for the same shift.
        This is called after initial assignment to handle over-subscription.
        """
        # Get all pending bids
        bids = [bid for bid in shift.bids if bid.status == 'pending']
        
        # Get current assignments
        current_assignments = {a.staff_id: a for a in shift.assignments if a.status == 'confirmed'}
        
        # Find conflicts (multiple bids for same shift)
        if len(bids) <= shift.required_staff_count:
            return []  # No conflicts
        
        # Sort by bid amount and select top ones
        bids.sort(key=lambda b: (-b.bid_amount, b.created_at))
        selected_bids = bids[:shift.required_staff_count]
        selected_staff_ids = {bid.staff_id for bid in selected_bids}
        
        # Find staff who bid but weren't selected
        conflicts = []
        for bid in bids:
            if bid.staff_id not in selected_staff_ids:
                conflicts.append(bid)
        
        return conflicts
    
    def get_strategy_name(self) -> str:
        return "Opt-In/Bidding"
