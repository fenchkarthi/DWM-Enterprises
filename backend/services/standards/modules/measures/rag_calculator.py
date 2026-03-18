from dwm_shared.schemas.enums import RAGStatus
from dwm_shared.models.measures import MeasureTarget
from dwm_shared.utils.exceptions import ValidationError

class RAGCalculator:
    def calculate_variance_pct(self, actual: float, target: float, better_direction: str) -> float:
        """
        Calculates the percentage variance from target based on 'better_direction'.
        Positive variance always means performance is better than target,
        Negative variance always means performance is worse than target.
        """
        if target == 0:
            if actual == 0:
                return 0.0
            return float('inf') if (actual > 0 and better_direction == 'HIGHER') or (actual < 0 and better_direction == 'LOWER') else float('-inf')

        variance = (actual - target) / abs(target) * 100

        if better_direction == 'LOWER':
            variance = -variance

        return variance

    def calculate_rag_status(self, actual_value: float, target: MeasureTarget, better_direction: str) -> str:
        """
        Algorithm 8.4 - Dynamic RAG Status Calculation
        Calculates RAG (Red, Amber, Green) status based on actual value, configured thresholds, 
        and the indicator's better direction logic.
        """
        if target.green_threshold is None or target.red_threshold is None:
            raise ValidationError("Target is missing thresholds required for RAG calculation.")

        if better_direction == 'HIGHER':
            if actual_value >= target.green_threshold:
                return RAGStatus.GREEN
            elif actual_value <= target.red_threshold:
                return RAGStatus.RED
            else:
                return RAGStatus.AMBER

        elif better_direction == 'LOWER':
            if actual_value <= target.green_threshold:
                return RAGStatus.GREEN
            elif actual_value >= target.red_threshold:
                return RAGStatus.RED
            else:
                return RAGStatus.AMBER

        elif better_direction == 'RANGE':
            # For RANGE, we expect both upper and lower thresholds, often expressed in the target limits or Amber/Red thresholds
            # Simplified for generic implementation:
            if target.amber_threshold is not None:
                # Assuming Green is between Amber and Red is outside... complex to genericize without upper/lower bands
                # For this implementation, returning AMBER as fallback if logic isn't fully defined for RANGE
                pass
            return RAGStatus.AMBER

        return RAGStatus.GRAY # Unknown/Not Configured
