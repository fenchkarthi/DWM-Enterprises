from uuid import UUID
from dwm_shared.models.governance import ApprovalRequest, ApprovalStep
from clients.core_client import core_client
import structlog

logger = structlog.get_logger()

class WorkflowResolver:
    async def resolve_steps(self, req: ApprovalRequest) -> list[ApprovalStep]:
        """
        Policy -> Steps resolution.
        Mock implementation. In reality, reads tenant configuration for workflow policies.
        For DWM, it usually resolves head of department, then QMS manager.
        """
        # Resolving via Core Service Org tree
        steps = []
        try:
            tree = await core_client.get_org_tree(str(req.tenant_id))
            # Just add dummy steps for demonstration of the flow
            steps.append(
                ApprovalStep(
                    tenant_id=req.tenant_id,
                    request_id=req.request_id,
                    step_order=1,
                    required_role="DEPARTMENT_HEAD",
                    status="PENDING"
                )
            )
            steps.append(
                ApprovalStep(
                    tenant_id=req.tenant_id,
                    request_id=req.request_id,
                    step_order=2,
                    required_role="QMS_MANAGER",
                    status="PENDING"
                )
            )
        except Exception as e:
            logger.error("workflow_resolution_failed", error=str(e))
            # Fallback
            steps.append(
                ApprovalStep(
                    tenant_id=req.tenant_id,
                    request_id=req.request_id,
                    step_order=1,
                    required_role="ADMIN",
                    status="PENDING"
                )
            )
        return steps
