from sqlalchemy.orm import Session
from typing import Dict, Any
import logging
from app.models.model_registry import ModelRegistry
from app.models.risk_history import RiskHistory
from app.models.fairness_metric import FairnessMetric
from app.models.governance_policy import GovernancePolicy
from app.database.session import SessionLocal

logger = logging.getLogger(__name__)


def evaluate_model_governance(db: Session, model_id: int) -> Dict:
    """
    Evaluate model governance status based on policy
    
    Safe logic: Returns current status if policy missing
    
    Rules:
    - If risk_score > max_allowed_mri → blocked
    - Elif disparity_score > max_allowed_disparity → at_risk
    - Elif risk_score > approval_required_above_mri → at_risk
    - Else → approved
    """
    # Get model
    model = db.query(ModelRegistry).filter(ModelRegistry.id == model_id).first()
    if not model:
        return {"status": "draft", "reason": "Model not found"}
    
    # Get active policy (safe: if none, return current status)
    policy = db.query(GovernancePolicy).filter(
        GovernancePolicy.active == True
    ).first()
    
    if not policy:
        return {
            "status": model.status or "draft",
            "reason": "No active policy",
            "policies_applied": []
        }
    
    # Get latest risk score (safe: if none, assume 0)
    latest_risk = db.query(RiskHistory).filter(
        RiskHistory.model_id == model_id
    ).order_by(RiskHistory.timestamp.desc()).first()
    
    risk_score = latest_risk.risk_score if latest_risk else 0.0
    
    # Get latest disparity score (safe: if none, assume 0)
    latest_fairness = db.query(FairnessMetric).filter(
        FairnessMetric.model_id == model_id
    ).order_by(FairnessMetric.timestamp.desc()).first()
    
    disparity_score = latest_fairness.disparity_score if latest_fairness else 0.0
    
    # Evaluate governance rules
    if risk_score > policy.max_allowed_mri:
        new_status = "blocked"
        reason = f"Risk score {risk_score} exceeds max allowed {policy.max_allowed_mri}"
    elif disparity_score > policy.max_allowed_disparity:
        new_status = "at_risk"
        reason = f"Disparity {disparity_score} exceeds max allowed {policy.max_allowed_disparity}"
    elif risk_score > policy.approval_required_above_mri:
        new_status = "at_risk"
        reason = f"Risk score {risk_score} requires approval (threshold {policy.approval_required_above_mri})"
    else:
        new_status = "approved"
        reason = "All governance checks passed"
    
    # Update model status safely
    model.status = new_status
    db.commit()
    
    return {
        "status": new_status,
        "reason": reason,
        "risk_score": risk_score,
        "disparity_score": disparity_score,
        # For now a single active policy is supported; returned as list for UI
        "policies_applied": [policy.name] if getattr(policy, "name", None) else []
    }


async def get_governance_explanation_with_ai(
    db: Session, 
    model_id: int
) -> Dict[str, Any]:
    """
    Get governance decision explanation powered by algorithm + RunAnywhere SDK.
    """
    try:
        from app.services.phase6 import get_runanywhere_client
        
        # Get governance evaluation first
        governance_result = evaluate_model_governance(db, model_id)
        
        # Get model and metrics for AI analysis
        model = db.query(ModelRegistry).filter(ModelRegistry.id == model_id).first()
        if not model:
            return governance_result
        
        latest_risk = db.query(RiskHistory).filter(
            RiskHistory.model_id == model_id
        ).order_by(RiskHistory.timestamp.desc()).first()
        
        risk_score = latest_risk.risk_score if latest_risk else 0.0
        drift_component = latest_risk.drift_component if latest_risk else 0.0
        fairness_component = latest_risk.fairness_component if latest_risk else 0.0
        
        # Algorithmic Assessment
        risk_level = "critical" if risk_score > 80 else "high" if risk_score > 60 else "medium" if risk_score > 30 else "low"
        drift_status = "detected" if drift_component > 30 else "stable"
        fairness_status = "concerning" if fairness_component > 30 else "acceptable"
        
        # Base Algorithmic Explanation
        algo_explanation = f"Model {model.model_name} (v{model.version}) exhibits a {risk_level} overall risk (Score: {risk_score:.1f}). "
        if drift_status == "detected":
            algo_explanation += f"Significant data drift was detected contributing to the risk. "
        if fairness_status == "concerning":
            algo_explanation += f"Fairness metrics show concerning bias disparities. "
            
        if governance_result["status"] == "blocked":
            algo_explanation += "The model violates mandatory governance policies and is blocked from deployment."
        elif governance_result["status"] == "at_risk":
            algo_explanation += "The model requires manual override for deployment due to elevated risk indicators."
        else:
            algo_explanation += "The model operates within acceptable governance thresholds."

        # Base Algorithmic Recommendations
        algo_recs = []
        if drift_status == "detected":
            algo_recs.append("Retrain model on recent data distributions to resolve drift.")
        if fairness_status == "concerning":
            algo_recs.append("Investigate protected feature correlations and apply bias mitigation techniques.")
        if not algo_recs:
            algo_recs.append("Continue standard monitoring.")

        # Try to enhance with RunAnywhere SDK
        is_real_ai = False
        final_explanation = algo_explanation
        final_recs = algo_recs

        try:
            runanywhere = get_runanywhere_client()
            # Attempt to use RunAnywhere AI SDK (if available)
            if hasattr(runanywhere, "generate_explanation"):
                ai_result = await runanywhere.generate_explanation(
                    risk_score=risk_score,
                    fairness_score=fairness_component / 100.0,
                    threshold=80.0
                )
                if ai_result and ai_result.get("explanation"):
                    final_explanation = f"[RunAnywhere Intelligence] {ai_result.get('explanation')}\n\n[System Context] {algo_explanation}"
                    final_recs = ai_result.get("recommendations", algo_recs)
                    is_real_ai = True
        except Exception as sdk_err:
            logger.warning(f"RunAnywhere SDK enhancement failed, using algorithm: {sdk_err}")

        # Return standardized payload expected by GovernancePage.tsx
        return {
            "status": governance_result["status"],
            "reason": governance_result["reason"],
            "explanation": final_explanation,
            "risk_level": risk_level,
            "drift_status": drift_status,
            "fairness_status": fairness_status,
            "recommendations": final_recs,
            "is_real_ai": is_real_ai,
            "risk_score": risk_score,
            "disparity_score": governance_result.get("disparity_score", 0.0)
        }
        
    except Exception as e:
        logger.error(f"Error getting governance explanation: {str(e)}")
        # Fallback payload matching UI schema
        return {
            "status": "pending",
            "reason": "Evaluation error",
            "explanation": "Failed to generate explanation due to an internal error.",
            "risk_level": "unknown",
            "drift_status": "unknown",
            "fairness_status": "unknown",
            "recommendations": ["Check system logs for details"],
            "is_real_ai": False
        }


def _merge_governance_and_ai(governance_status: str, ai_status: str) -> str:
    """
    Merge governance and AI assessment to provide combined recommendation.
    
    Rules:
    - If either says blocked/risky → block
    - If both say approved → approve
    - If mixed → at_risk (require approval)
    """
    if governance_status == "blocked" or ai_status == "elevated":
        return "blocked"
    elif governance_status == "at_risk" or ai_status == "concerning":
        return "at_risk"
    else:
        return "approved"


def get_policy() -> GovernancePolicy:
    """Get active governance policy"""
    db = SessionLocal()
    try:
        return db.query(GovernancePolicy).filter(
            GovernancePolicy.active == True
        ).first()
    finally:
        db.close()
