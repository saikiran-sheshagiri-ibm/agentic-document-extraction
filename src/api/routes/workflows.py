"""Workflow endpoints."""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter()


class WorkflowStartRequest(BaseModel):
    """Request to start a workflow."""

    document_id: str
    tenant_id: str
    workflow_type: str


class WorkflowStartResponse(BaseModel):
    """Response from starting a workflow."""

    workflow_id: str
    status: str
    message: str


@router.post("/start", response_model=WorkflowStartResponse)
async def start_workflow(request: WorkflowStartRequest) -> WorkflowStartResponse:
    """
    Start a document processing workflow.

    Args:
        request: Workflow start request

    Returns:
        Workflow start response
    """
    # Placeholder - will be implemented with orchestration layer
    logger.info(f"Starting workflow for document {request.document_id}")

    return WorkflowStartResponse(
        workflow_id=f"workflow-{request.document_id}",
        status="started",
        message="Workflow started successfully",
    )


@router.get("/{workflow_id}")
async def get_workflow_status(workflow_id: str) -> dict[str, str]:
    """
    Get workflow status.

    Args:
        workflow_id: Workflow identifier

    Returns:
        Workflow status
    """
    # Placeholder - will be implemented with orchestration layer
    return {
        "workflow_id": workflow_id,
        "status": "running",
        "message": "Workflow is in progress",
    }
