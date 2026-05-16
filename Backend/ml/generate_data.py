"""
generate_data.py
Run this on Day 1 if you don't have real GeM data yet.
Generates 500 realistic synthetic tender records.
"""
import pandas as pd
import numpy as np
import os

np.random.seed(42)
N = 500

departments = [
    "Ministry of Road Transport", "Ministry of Railways",
    "Ministry of Defence", "Ministry of Health",
    "Ministry of Education", "Ministry of Agriculture",
    "State PWD", "Municipal Corporation", "BSNL", "ONGC"
]
states = [
    "Tamil Nadu", "Maharashtra", "Uttar Pradesh", "Karnataka",
    "Rajasthan", "Gujarat", "West Bengal", "Delhi", "Kerala", "Bihar"
]
categories = ["Construction", "IT Services", "Medical Supplies",
               "Equipment", "Consulting", "Maintenance", "Security"]

def generate_tenders(n=N):
    data = []
    for i in range(n):
        # ~15% are suspicious
        is_suspicious = np.random.random() < 0.15

        dept = np.random.choice(departments)
        state = np.random.choice(states)
        category = np.random.choice(categories)

        base_price = np.random.lognormal(mean=13, sigma=1.5)

        if is_suspicious:
            num_bidders = np.random.choice([1, 1, 1, 2])
            bid_window = np.random.randint(1, 5)
            awarded_price = base_price * np.random.uniform(1.4, 2.5)
            company_age = np.random.randint(0, 2)
            past_win_rate = np.random.uniform(0.7, 1.0)
        else:
            num_bidders = np.random.randint(3, 15)
            bid_window = np.random.randint(14, 45)
            awarded_price = base_price * np.random.uniform(0.85, 1.15)
            company_age = np.random.randint(3, 25)
            past_win_rate = np.random.uniform(0.1, 0.5)

        median_market_price = base_price
        price_deviation = (awarded_price - median_market_price) / median_market_price

        data.append({
            "tender_id": f"TND-{2024}-{i+1:04d}",
            "department": dept,
            "state": state,
            "category": category,
            "estimated_value_lakhs": round(base_price / 100000, 2),
            "awarded_value_lakhs": round(awarded_price / 100000, 2),
            "num_bidders": num_bidders,
            "bid_window_days": bid_window,
            "company_age_years": company_age,
            "past_win_rate": round(past_win_rate, 3),
            "price_deviation_pct": round(price_deviation * 100, 2),
            "single_bidder": int(num_bidders == 1),
            "is_suspicious": int(is_suspicious)   # label for XGBoost training only
        })

    return pd.DataFrame(data)

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    df = generate_tenders()
    df.to_csv("data/tenders.csv", index=False)
    print(f"Generated {len(df)} tender records → data/tenders.csv")
    print(f"Suspicious tenders: {df['is_suspicious'].sum()} ({df['is_suspicious'].mean()*100:.1f}%)")
    print(df.head(3).to_string())
