"""
Synthetic Models API Endpoints

Provides REST API for managing synthetic models:
- Create/Update/Delete synthetic model configurations
- Start/Stop generation
- Get status and statistics
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging

from app.database.session import get_db
from app.api.deps import get_current_active_user, require_roles
from app.models.user import User
from app.models.synthetic_model import SyntheticModel
from app.models.model_registry import ModelRegistry
from app.schemas.synthetic_model import (
    SyntheticModelCreateRequest,
    SyntheticModelUpdateRequest,
    SyntheticModelResponse,
    SyntheticModelStatusResponse,
    SyntheticModelStatsResponse
)
from app.services.synthetic.synthetic_model_engine import SyntheticModelEngine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/synthetic", tags=["synthetic-models"])

# Global dictionary to track running engines
# In production, this should use Redis or similar for distributed systems
_running_engines: dict[int, SyntheticModelEngine] = {}


@router.post("/models", response_model=SyntheticModelResponse, status_code=status.HTTP_201_CREATED)
def create_synthetic_model(
    request: SyntheticModelCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "ml_engineer"]))
):
    """
    Create a new synthetic model configuration
    
    Requires: admin or ml_engineer role
    """
    # Verify target model exists
    model_id = request.config.model_id
    model = db.query(ModelRegistry).filter(ModelRegistry.id == model_id).first()
    if not model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model {model_id} not found"
        )
    
    # Create synthetic model
    synthetic_model = SyntheticModel(
        name=request.name,
        model_id=model_id,
        config=request.config.dict(),
        state=None,
        active=False,
        status="stopped",
        created_by=current_user.id,
        total_predictions_generated=0
    )
    
    db.add(synthetic_model)
    db.commit()
    db.refresh(synthetic_model)
    
    logger.info(
        f"Synthetic model created: id={synthetic_model.id}, "
        f"name={request.name}, model_id={model_id}, user={current_user.email}"
    )
    
    return synthetic_model


@router.get("/models", response_model=List[SyntheticModelResponse])
def list_synthetic_models(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    List all synthetic models
    """
    models = db.query(SyntheticModel).offset(skip).limit(limit).all()
    return models


@router.get("/models/{synthetic_model_id}", response_model=SyntheticModelResponse)
def get_synthetic_model(
    synthetic_model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a synthetic model by ID
    """
    synthetic_model = db.query(SyntheticModel).filter(
        SyntheticModel.id == synthetic_model_id
    ).first()
    
    if not synthetic_model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Synthetic model {synthetic_model_id} not found"
        )
    
    return synthetic_model


@router.put("/models/{synthetic_model_id}", response_model=SyntheticModelResponse)
def update_synthetic_model(
    synthetic_model_id: int,
    request: SyntheticModelUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "ml_engineer"]))
):
    """
    Update a synthetic model configuration
    
    Cannot update while running. Stop first, then update.
    Requires: admin or ml_engineer role
    """
    synthetic_model = db.query(SyntheticModel).filter(
        SyntheticModel.id == synthetic_model_id
    ).first()
    
    if not synthetic_model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Synthetic model {synthetic_model_id} not found"
        )
    
    # Check if running
    if synthetic_model.active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update while running. Stop the model first."
        )
    
    # Update fields
    if request.name is not None:
        synthetic_model.name = request.name
    
    if request.config is not None:
        synthetic_model.config = request.config.dict()
    
    db.commit()
    db.refresh(synthetic_model)
    
    logger.info(
        f"Synthetic model updated: id={synthetic_model_id}, user={current_user.email}"
    )
    
    return synthetic_model


@router.delete("/models/{synthetic_model_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_synthetic_model(
    synthetic_model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"]))
):
    """
    Delete a synthetic model
    
    Must be stopped before deletion.
    Requires: admin role
    """
    synthetic_model = db.query(SyntheticModel).filter(
        SyntheticModel.id == synthetic_model_id
    ).first()
    
    if not synthetic_model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Synthetic model {synthetic_model_id} not found"
        )
    
    # Check if running
    if synthetic_model.active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete while running. Stop the model first."
        )
    
    db.delete(synthetic_model)
    db.commit()
    
    logger.info(
        f"Synthetic model deleted: id={synthetic_model_id}, user={current_user.email}"
    )
    
    return None


@router.post("/models/{synthetic_model_id}/start", response_model=SyntheticModelStatusResponse)
async def start_synthetic_model(
    synthetic_model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "ml_engineer"]))
):
    """
    Start generating predictions
    
    Requires: admin or ml_engineer role
    """
    synthetic_model = db.query(SyntheticModel).filter(
        SyntheticModel.id == synthetic_model_id
    ).first()
    
    if not synthetic_model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Synthetic model {synthetic_model_id} not found"
        )
    
    # Check if already running
    if synthetic_model_id in _running_engines:
        engine = _running_engines[synthetic_model_id]
        if engine.running:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Synthetic model is already running"
            )
    
    # Create and start engine
    try:
        engine = SyntheticModelEngine(
            synthetic_model_id=synthetic_model_id,
            config=synthetic_model.config,
            db=db
        )
        
        await engine.start()
        
        # Store in global dict
        _running_engines[synthetic_model_id] = engine
        
        logger.info(
            f"Synthetic model started: id={synthetic_model_id}, "
            f"model_id={synthetic_model.model_id}, user={current_user.email}"
        )
        
        # Return status
        return SyntheticModelStatusResponse(
            id=synthetic_model.id,
            name=synthetic_model.name,
            model_id=synthetic_model.model_id,
            active=True,
            status="running",
            total_predictions_generated=synthetic_model.total_predictions_generated,
            started_at=synthetic_model.started_at,
            stopped_at=synthetic_model.stopped_at,
            stats=engine.get_stats()
        )
        
    except Exception as e:
        logger.error(f"Failed to start synthetic model: {e}", exc_info=True)
        
        # Update status to error
        synthetic_model.status = "error"
        synthetic_model.last_error = str(e)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start: {str(e)}"
        )


@router.post("/models/{synthetic_model_id}/stop", response_model=SyntheticModelStatusResponse)
async def stop_synthetic_model(
    synthetic_model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "ml_engineer"]))
):
    """
    Stop generating predictions
    
    Requires: admin or ml_engineer role
    """
    synthetic_model = db.query(SyntheticModel).filter(
        SyntheticModel.id == synthetic_model_id
    ).first()
    
    if not synthetic_model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Synthetic model {synthetic_model_id} not found"
        )
    
    # Check if running
    if synthetic_model_id not in _running_engines:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Synthetic model is not running"
        )
    
    engine = _running_engines[synthetic_model_id]
    
    try:
        await engine.stop()
        
        # Remove from global dict
        del _running_engines[synthetic_model_id]
        
        logger.info(
            f"Synthetic model stopped: id={synthetic_model_id}, "
            f"total_generated={engine.total_generated}, user={current_user.email}"
        )
        
        # Refresh from DB to get updated values
        db.refresh(synthetic_model)
        
        return SyntheticModelStatusResponse(
            id=synthetic_model.id,
            name=synthetic_model.name,
            model_id=synthetic_model.model_id,
            active=False,
            status="stopped",
            total_predictions_generated=synthetic_model.total_predictions_generated,
            started_at=synthetic_model.started_at,
            stopped_at=synthetic_model.stopped_at,
            stats=None
        )
        
    except Exception as e:
        logger.error(f"Failed to stop synthetic model: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to stop: {str(e)}"
        )


@router.get("/models/{synthetic_model_id}/status", response_model=SyntheticModelStatusResponse)
def get_synthetic_model_status(
    synthetic_model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current status and statistics
    """
    synthetic_model = db.query(SyntheticModel).filter(
        SyntheticModel.id == synthetic_model_id
    ).first()
    
    if not synthetic_model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Synthetic model {synthetic_model_id} not found"
        )
    
    # Get live stats if running
    stats = None
    if synthetic_model_id in _running_engines:
        engine = _running_engines[synthetic_model_id]
        stats = engine.get_stats()
    
    return SyntheticModelStatusResponse(
        id=synthetic_model.id,
        name=synthetic_model.name,
        model_id=synthetic_model.model_id,
        active=synthetic_model.active,
        status=synthetic_model.status,
        total_predictions_generated=synthetic_model.total_predictions_generated,
        started_at=synthetic_model.started_at,
        stopped_at=synthetic_model.stopped_at,
        stats=stats
    )


@router.get("/models/{synthetic_model_id}/stats", response_model=SyntheticModelStatsResponse)
def get_synthetic_model_stats(
    synthetic_model_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get detailed runtime statistics
    
    Only available while running.
    """
    if synthetic_model_id not in _running_engines:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Synthetic model is not running"
        )
    
    engine = _running_engines[synthetic_model_id]
    return SyntheticModelStatsResponse(**engine.get_stats())
