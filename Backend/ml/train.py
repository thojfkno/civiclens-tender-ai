"""
train.py  -  Train Isolation Forest + XGBoost + generate SHAP values
Run: python -m ml.train
"""
import os, json
import pandas as pd
import numpy as np
import joblib
import shap
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from xgboost import XGBClassifier
from features import get_feature_matrix, FEATURE_COLS

MODEL_DIR = "ml/models"
os.makedirs(MODEL_DIR, exist_ok=True)

def train():
    # ---------- Load data ----------
    df = pd.read_csv("data/tenders.csv")
    print(f"Loaded {len(df)} tenders")

    X = get_feature_matrix(df)

    # ---------- Isolation Forest (unsupervised) ----------
    print("\nTraining Isolation Forest...")
    iso = IsolationForest(
        n_estimators=200,
        contamination=0.15,
        random_state=42,
        n_jobs=-1
    )
    iso.fit(X)
    # Score: sklearn returns -1=anomaly, 1=normal. Convert to 0-1 probability.
    iso_raw = iso.decision_function(X)          # higher = more normal
    iso_scores = 1 - (iso_raw - iso_raw.min()) / (iso_raw.max() - iso_raw.min())
    df["iso_score"] = iso_scores
    joblib.dump(iso, f"{MODEL_DIR}/isolation_forest.pkl")
    print(f"Isolation Forest trained. Flagged {(iso_scores > 0.65).sum()} tenders.")

    # ---------- XGBoost (supervised) ----------
    print("\nTraining XGBoost...")
    y = df["is_suspicious"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    xgb = XGBClassifier(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.05,
        use_label_encoder=False,
        eval_metric="logloss",
        random_state=42,
        n_jobs=-1
    )
    xgb.fit(X_tr, y_tr, eval_set=[(X_te, y_te)], verbose=False)
    xgb_proba = xgb.predict_proba(X)[:, 1]
    df["xgb_score"] = xgb_proba

    print("\nXGBoost evaluation on test set:")
    print(classification_report(y_te, xgb.predict(X_te)))
    joblib.dump(xgb, f"{MODEL_DIR}/xgboost.pkl")

    # ---------- Final combined score ----------
    df["anomaly_score"] = (0.5 * df["iso_score"] + 0.5 * df["xgb_score"]).round(4)
    df["risk_level"] = pd.cut(
        df["anomaly_score"],
        bins=[0, 0.45, 0.65, 1.0],
        labels=["Safe", "Suspicious", "High Risk"]
    )

# ---------- Feature importance as explanation (XGBoost 3.x compatible) ----------
    print("\nGenerating feature explanations...")
    importance_scores = xgb.feature_importances_  # built-in, no SHAP needed

    shap_records = {}
    X_array = X.values  # convert to numpy

    for i, tid in enumerate(df["tender_id"]):
        row = X_array[i]
        # Score each feature: importance_weight * normalized_feature_value
        record = {}
        for j, feat in enumerate(FEATURE_COLS):
            raw_val = float(row[j])
            importance = float(importance_scores[j])
            # positive = pushes toward risky, negative = pushes toward safe
            direction = 1 if raw_val > float(X[feat].mean()) else -1
            record[feat] = round(importance * direction * raw_val * 0.1, 4)
        shap_records[tid] = record

    # ---------- Save scored dataset ----------
    df.to_csv("data/tenders_scored.csv", index=False)

    print(f"\nTraining complete!")
    print(f"  Safe:       {(df['risk_level']=='Safe').sum()}")
    print(f"  Suspicious: {(df['risk_level']=='Suspicious').sum()}")
    print(f"  High Risk:  {(df['risk_level']=='High Risk').sum()}")
    print(f"\nModels saved to: {MODEL_DIR}/")
    print(f"Scored data  → data/tenders_scored.csv")

if __name__ == "__main__":
    train()
