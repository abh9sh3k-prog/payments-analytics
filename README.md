# Digital Payments Transaction Analytics

Analyzes UPI/digital-wallet transaction data to surface transaction
trends, failure patterns, and geographic performance — built entirely
in Python and SQL.

**Stack:** Python (pandas, numpy) for data generation · SQLite/SQL for
KPI aggregation · matplotlib/seaborn for visualization

---

## Project Structure

```
payments-analytics/
├── README.md
├── requirements.txt
├── data/
│   ├── fact_transactions.csv
│   └── dim_users.csv
├── python/
│   ├── generate_transactions.py
│   ├── load_to_sqlite.py
│   └── analyze_and_visualize.py
├── sql/
│   └── kpi_queries.sql
└── outputs/
    ├── daily_kpis.csv
    ├── category_performance.csv
    ├── city_performance.csv
    ├── payment_method_mix.csv
    ├── hourly_pattern.csv
    └── charts/
        ├── 01_daily_trend.png
        ├── 02_category_value.png
        ├── 03_category_failure_rate.png
        ├── 04_payment_method_mix.png
        ├── 05_city_success_rate.png
        └── 06_hourly_pattern.png
```

---

## Dataset

Two tables forming a fact/dimension structure:

**`fact_transactions`** (20,000 rows) — one row per transaction

| Column              | Description                                     |
| ------------------- | ------------------------------------------------ |
| `transaction_id`    | Unique transaction ID                             |
| `user_id`           | Links to `dim_users`                              |
| `date`, `hour`      | When the transaction occurred                     |
| `city`, `city_tier` | Where the user is based                           |
| `merchant_category` | Grocery, Travel, E-commerce, P2P Transfer, etc.   |
| `payment_method`    | UPI, Wallet, Debit/Credit Card, Net Banking       |
| `device_type`       | Android / iOS                                     |
| `amount`            | Transaction value (₹)                             |
| `status`            | SUCCESS / FAILED                                  |

**`dim_users`** (800 rows) — `user_id`, `home_city`, `city_tier`

Data is synthetic, generated with a fixed random seed for
reproducibility. UPI dominates payment method share, failure rates
are slightly higher in Tier-3 cities and for Net Banking, and
transaction values vary by category — Travel and Peer-to-Peer
transfers carry the highest ticket sizes.

---

## SQL

Five queries in `sql/kpi_queries.sql`:

- **`daily_kpis`** — daily transaction count, value, and success rate
- **`category_performance`** — volume, value, and failure rate by
  merchant category
- **`city_performance`** — geographic breakdown, joining
  `fact_transactions` with `dim_users` to bring in city tier
- **`payment_method_mix`** — share of transactions and failure rate
  by payment method, using a subquery for percentage of total
- **`hourly_pattern`** — transaction volume by hour of day

Techniques used: `GROUP BY`, aggregate functions, `JOIN`,
`CASE WHEN` for conditional aggregation, and a correlated subquery.

---

## How to run it

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python python/generate_transactions.py
python python/load_to_sqlite.py
python python/analyze_and_visualize.py
```

All CSV reports and charts are written to `outputs/`, and an
executive summary prints to the console.

---

## Charts

### Daily Transaction Volume & Success Rate
![daily trend](outputs/charts/01_daily_trend.png)

### Transaction Value by Merchant Category
![category value](outputs/charts/02_category_value.png)

### Failure Rate by Merchant Category
![category failure rate](outputs/charts/03_category_failure_rate.png)

### Payment Method Mix
![payment method mix](outputs/charts/04_payment_method_mix.png)

### Success Rate by City
![city success rate](outputs/charts/05_city_success_rate.png)

### Transaction Volume by Hour of Day
![hourly pattern](outputs/charts/06_hourly_pattern.png)

---

## Key Insights

- UPI accounts for over half of transaction volume, consistent with
  real-world digital payments trends in India.
- Success rates dip in Tier-3 cities and for Net Banking transactions,
  pointing to infrastructure and redirect-flow friction respectively.
- Travel and Peer-to-Peer transfers drive disproportionate total
  value relative to their transaction counts, due to higher ticket
  size.
- Transaction volume peaks in the midday-to-evening window.

---

## Tools Used

| Tool                        | Purpose                              |
| ---------------------------- | ------------------------------------- |
| Python (pandas, numpy)       | Synthetic data generation             |
| SQLite / SQL                 | KPI aggregation, joins, subqueries    |
| matplotlib, seaborn          | Visualization                         |

## License

MIT
