from uuid import UUID
from dwm_shared.utils.exceptions import OwnershipGapError, AmbiguousOwnershipError
from .repo import AssignmentRepository

class OwnershipResolver:
    def __init__(self, repo: AssignmentRepository):
        self.repo = repo

    async def resolve_effective_owner(self, position_id: UUID, context: dict, tenant_id: UUID) -> UUID:
        """
        Algorithm 8.1 - 7-Step Ownership Resolution
        Finds the exact person responsible for an action based on position, context, 
        and delegation rules.
        """
        # Step 1: Default Assignment Evaluation
        # Evaluating Assignments + Context Overlays + Fallback Escalation
        
        assignments = list(await self.repo.get_active_assignments(position_id, tenant_id))
        
        if not assignments:
            # Step 5: Fallback Escalation
            return await self._fallback_escalation(position_id, context, tenant_id)
            
        if len(assignments) == 1:
            return assignments[0].person_id
            
        # Step 2: Contextual Overlay Resolution
        matched_assignments = []
        for a in assignments:
            contexts = await self.repo.get_assignment_contexts(a.assignment_id, tenant_id)
            ctx_dict = {c.dimension: c.dimension_value for c in contexts}
            
            # Check if assignment context matches request context
            matches = True
            for k, v in context.items():
                if k in ctx_dict and ctx_dict[k] != v:
                    matches = False
                    break
            if matches:
                matched_assignments.append(a)
                
        if len(matched_assignments) == 1:
            return matched_assignments[0].person_id
            
        if len(matched_assignments) > 1:
            # Step 1b: Primary Flag Tiebreaker
            primary = [a for a in matched_assignments if a.primary_flag]
            if len(primary) == 1:
                return primary[0].person_id
            elif len(primary) > 1:
                raise AmbiguousOwnershipError(str(position_id), [str(a.person_id) for a in primary])
            else:
                raise AmbiguousOwnershipError(str(position_id), [str(a.person_id) for a in matched_assignments])
                
        # If no match contextual overlay, fallback escalation
        return await self._fallback_escalation(position_id, context, tenant_id)

    async def _fallback_escalation(self, position_id: UUID, context: dict, tenant_id: UUID) -> UUID:
        position = await self.repo.get_position(position_id, tenant_id)
        if not position:
            raise OwnershipGapError(str(position_id), context)
            
        if position.reports_to_position_id:
            # Recursively find owner for manager position
            try:
                return await self.resolve_effective_owner(position.reports_to_position_id, context, tenant_id)
            except OwnershipGapError:
                pass # Try Org Head
                
        if position.org_unit_id:
            heads = await self.repo.get_org_heads(position.org_unit_id, tenant_id)
            if heads:
                return heads[0].person_id
                
        raise OwnershipGapError(str(position_id), context)
