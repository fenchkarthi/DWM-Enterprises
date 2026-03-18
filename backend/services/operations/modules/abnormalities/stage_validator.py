from dwm_shared.utils.exceptions import ValidationError
from dwm_shared.schemas.enums import AbnormalityStage
from dwm_shared.models.operations import Abnormality, CorrectiveAction
from typing import Sequence

class AbnormalityStageValidator:
    """
    Algorithm 8.5 - 10-Stage Abnormality Transition Validator
    """
    def validate_transition(self, current_stage: str, target_stage: str, actions: Sequence[CorrectiveAction]) -> bool:
        stages = [
            AbnormalityStage.REPORTED,
            AbnormalityStage.ASSIGNED,
            AbnormalityStage.CONTAINED,
            AbnormalityStage.OPEN_RCA,
            AbnormalityStage.RCA_L1_APPROVED,
            AbnormalityStage.RCA_L2_APPROVED,
            AbnormalityStage.ACTION_PLAN_CREATED,
            AbnormalityStage.ACTION_PLAN_EXECUTED,
            AbnormalityStage.SOP_LINKED,
            AbnormalityStage.CLOSED
        ]
        
        try:
            curr_idx = stages.index(current_stage)
            tgt_idx = stages.index(target_stage)
        except ValueError:
            raise ValidationError(f"Invalid stage provided: {current_stage} or {target_stage}")

        if tgt_idx != curr_idx + 1:
            raise ValidationError(f"Cannot skip stages or move backwards. Must transition from {current_stage} to {stages[curr_idx+1]}")

        if target_stage == AbnormalityStage.ACTION_PLAN_EXECUTED:
            open_actions = [a for a in actions if a.status != "COMPLETED"]
            if open_actions:
                raise ValidationError("Cannot move to ACTION_PLAN_EXECUTED: Not all corrective actions are completed.")

        return True
