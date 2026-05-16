import json, os
import pandas as pd
import numpy as np
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")
DATA_PATH = os.path.join(BASE_DIR, "..", "data", "tenders.csv")

FEATURE_COLS = [
    "num_bidders", "bid_window_days", "price_deviation_pct", "single_bidder",
    "company_age_years", "past_win_rate", "value_per_day", "bidder_price_ratio"
]

_scored_df = None

def _build_features(df):
    df = df.copy()
    df["value_per_day"] = df["estimated_value_lakhs"] / (df["bid_window_days"] + 1)
    df["bidder_price_ratio"] = df["num_bidders"] / (df["price_deviation_pct"].abs() + 1)
    return df

def _load():
    global _scored_df
    if _scored_df is not None:
        return

    df = pd.read_csv(DATA_PATH)
    df = _build_features(df)

    xgb = joblib.load(os.path.join(MODEL_DIR, "xgboost.pkl"))
    iso = joblib.load(os.path.join(MODEL_DIR, "isolation_forest.pkl"))

    X = df[FEATURE_COLS]

    xgb_scores = xgb.predict_proba(X)[:, 1]
    iso_scores = iso.decision_function(X)
    iso_norm = (iso_scores - iso_scores.min()) / (iso_scores.max() - iso_scores.min())
    combined = 0.6 * xgb_scores + 0.4 * (1 - iso_norm)

    df["anomaly_score"] = combined.round(3)
    df["risk_level"] = df["anomaly_score"].apply(
        lambda s: "High Risk" if s > 0.65 else ("Suspicious" if s > 0.4 else "Safe")
    )

    importance = xgb.feature_importances_
    imp_dict = {f: round(float(importance[i]), 4) for i, f in enumerate(FEATURE_COLS)}
    df["_importance"] = json.dumps(imp_dict)
    df["_raw"] = df[FEATURE_COLS].apply(
        lambda row: json.dumps({f: round(float(row[f]), 3) for f in FEATURE_COLS}), axis=1
    )

    _scored_df = df

def get_all_tenders():
    _load()
    cols = ["tender_id","department","state","category",
            "estimated_value_lakhs","awarded_value_lakhs",
            "num_bidders","bid_window_days","anomaly_score","risk_level"]
    return _scored_df[cols].to_dict(orient="records")

def get_flagged_tenders(threshold=0.65):
    _load()
    cols = ["tender_id","department","state","category",
            "estimated_value_lakhs","awarded_value_lakhs",
            "num_bidders","bid_window_days","anomaly_score","risk_level"]
    return _scored_df[_scored_df["anomaly_score"] >= threshold].sort_values(
        "anomaly_score", ascending=False)[cols].to_dict(orient="records")

def get_explanation(tender_id: str):
    _load()
    rows = _scored_df[_scored_df["tender_id"] == tender_id]
    if rows.empty:
        return None
    row = rows.iloc[0]
    importance = json.loads(row["_importance"])
    raw = json.loads(row["_raw"])
    top = sorted(importance.items(), key=lambda x: abs(x[1]), reverse=True)[:5]
    return {
        "tender_id": tender_id,
        "anomaly_score": row["anomaly_score"],
        "risk_level": row["risk_level"],
        "top_reasons": [
            {"feature": f, "impact": v,
             "direction": "increases risk" if v > 0 else "decreases risk"}
            for f, v in top
        ],
        "raw_features": raw
    }

def get_stats():
    _load()
    df = _scored_df
    dept_risk = df.groupby("department")["anomaly_score"].mean().sort_values(ascending=False)
    return {
        "total": len(df),
        "flagged": int((df["risk_level"] == "High Risk").sum()),
        "suspicious": int((df["risk_level"] == "Suspicious").sum()),
        "safe": int((df["risk_level"] == "Safe").sum()),
        "avg_score": round(float(df["anomaly_score"].mean()), 3),
        "highest_risk_dept": dept_risk.index[0]
    }