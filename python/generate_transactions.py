"""
generate_transactions.py
-------------------------
Generates a synthetic digital-payments (UPI-style) transaction dataset,
modeled loosely on the kind of data a payments company like PhonePe
would analyze: who paid whom, how much, through which channel, in
which city, and whether it succeeded or failed.

Synthetic data, built to resemble real transaction logs.
"""

import numpy as np
import pandas as pd

np.random.seed(42)

# ---------------------------------------------------------
# 1. Reference data (dimensions)
# ---------------------------------------------------------
CITIES = ["Delhi", "Mumbai", "Bengaluru", "Hyderabad", "Pune",
          "Chennai", "Kolkata", "Ahmedabad", "Jaipur", "Lucknow"]

# Tier assignment affects transaction volume & failure rate
CITY_TIER = {
    "Delhi": 1, "Mumbai": 1, "Bengaluru": 1,
    "Hyderabad": 2, "Pune": 2, "Chennai": 2,
    "Kolkata": 2, "Ahmedabad": 2,
    "Jaipur": 3, "Lucknow": 3,
}

MERCHANT_CATEGORIES = [
    "Grocery", "Food Delivery", "Recharge & Bills", "Fuel",
    "E-commerce", "Peer-to-Peer Transfer", "Entertainment",
    "Travel", "Pharmacy", "DTH/Subscription",
]

PAYMENT_METHODS = ["UPI", "Wallet", "Debit Card", "Credit Card", "Net Banking"]
PAYMENT_METHOD_WEIGHTS = [0.55, 0.15, 0.15, 0.10, 0.05]  # UPI dominates, realistically

DEVICE_TYPES = ["Android", "iOS"]

NUM_USERS = 800
NUM_TRANSACTIONS = 20000
DATE_RANGE = pd.date_range(start="2025-07-01", end="2025-09-30", freq="D")

# ---------------------------------------------------------
# 2. Create a pool of users, each tied to a home city
# ---------------------------------------------------------
users = pd.DataFrame({
    "user_id": range(1, NUM_USERS + 1),
    "home_city": np.random.choice(CITIES, size=NUM_USERS),
})
users["city_tier"] = users["home_city"].map(CITY_TIER)

# ---------------------------------------------------------
# 3. Generate transactions
# ---------------------------------------------------------
rows = []
for txn_id in range(1, NUM_TRANSACTIONS + 1):
    user = users.sample(1).iloc[0]
    city = user["home_city"]
    tier = user["city_tier"]

    date = np.random.choice(DATE_RANGE)
    hour = int(np.clip(np.random.normal(loc=14, scale=5), 0, 23))  # peaks midday-evening

    category = np.random.choice(MERCHANT_CATEGORIES)
    method = np.random.choice(PAYMENT_METHODS, p=PAYMENT_METHOD_WEIGHTS)
    device = np.random.choice(DEVICE_TYPES, p=[0.75, 0.25])

    # Transaction amount varies by category
    base_amount = {
        "Grocery": 600, "Food Delivery": 350, "Recharge & Bills": 300,
        "Fuel": 800, "E-commerce": 1500, "Peer-to-Peer Transfer": 2000,
        "Entertainment": 400, "Travel": 3000, "Pharmacy": 450,
        "DTH/Subscription": 250,
    }[category]
    amount = round(max(np.random.exponential(scale=base_amount), 10), 2)

    # Failure rate is slightly higher in tier-3 cities (weaker network/infra)
    # and slightly higher for Net Banking (more redirects = more drop-off)
    fail_prob = 0.03 + (0.02 if tier == 3 else 0) + (0.03 if method == "Net Banking" else 0)
    status = np.random.choice(["SUCCESS", "FAILED"], p=[1 - fail_prob, fail_prob])

    rows.append({
        "transaction_id": txn_id,
        "user_id": user["user_id"],
        "date": pd.Timestamp(date).strftime("%Y-%m-%d"),
        "hour": hour,
        "city": city,
        "city_tier": tier,
        "merchant_category": category,
        "payment_method": method,
        "device_type": device,
        "amount": amount,
        "status": status,
    })

transactions = pd.DataFrame(rows)

# ---------------------------------------------------------
# 4. Save both tables (this becomes a simple star schema:
#    fact_transactions + dim_users)
# ---------------------------------------------------------
transactions.to_csv("data/fact_transactions.csv", index=False)
users.to_csv("data/dim_users.csv", index=False)

print(f"Created data/fact_transactions.csv with {len(transactions)} rows")
print(f"Created data/dim_users.csv with {len(users)} rows")
