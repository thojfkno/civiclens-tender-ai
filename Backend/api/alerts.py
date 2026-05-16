from fastapi import APIRouter
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ml'))
from predict import get_all_tenders, _load

router = APIRouter()

@router.get("/alerts")
def get_alerts():
    _load()
    tenders = get_all_tenders()
    high_risk = [t for t in tenders if t["risk_level"] == "High Risk"]
    high_risk.sort(key=lambda x: x["anomaly_score"], reverse=True)
    return {
        "total_alerts": len(high_risk),
        "alerts": [
            {
                "tender_id": t["tender_id"],
                "department": t["department"],
                "state": t["state"],
                "anomaly_score": t["anomaly_score"],
                "estimated_value_lakhs": t["estimated_value_lakhs"],
                "severity": "Critical" if t["anomaly_score"] > 0.85 else "High"
            }
            for t in high_risk[:20]
        ]
    }