## OTIENO WHOLESALE CHURN ANALYSIS

https://ray-fullanalysisandpresentationwholesalesupply-app.streamlit.app

An orders analysis for Otieno Wholesale Supplies: raw, messy Excel data cleaned, analysed, charted and reported.

>The data used in this project is synthetic, generated for analysis practice.

## DATA PROJECT BRIEF

| | |
|---|---|
| **Client** |	Otieno Wholesale Supplies, Mombasa Road |
| **Question** | Which customers are at risk of churning, and what does the revenue impact look like? |
| **Data sources** | 2 months of order history from Excel workbook (provided by client) |
| **Deliverables** | 4-page PDF report + 5-slide deck + interactive dashboard + at-risk customer list in Excel |
| **Timeline** | 5 days. Daily milestone agreed in advance. |
| **Price** | KES 25,000 |

## DATA ACQUISITION AND CLEANING

Audit script checks for:

1. Blank rows
2. Duplicate rows
3. Missing county
4. Misspelled county
5. Price stored as text
6. Negative quantities


Cleaning pipeline can be reused every month. It:

1. Drops blank spacer rows from Excel file
2. Drops exact duplicates (same order number, date and amount entered twice)
3. Standardises the counties and labels blank counties "Unknown"
4. Converts prices to numbers
5. Flags the negative values as returns and keeps them
6. Saves a cleaned file as CSV for analysis 
7. Saves the cleaning log as CSV 

## DATA QUALITY NOTE: OTIENO WHOLESALE, AUG TO SEP 2026

**Source:** otieno_orders.xlsx, sheet "Orders", received Monday. Original kept unchanged.
**Rows received:** 185. Rows analysed: 174.
**Removed:** 5 blank rows, 6 duplicate orders.
**Corrected:** county names standardised (17 spellings to 10 counties); 57 prices converted from text.
**Kept but flagged:** 3 returns (negative quantity); 4 orders with no county, labelled Unknown.
**Confirmed with client:** order count, customer count and net revenue.
**Limits:** two months of data only. Seasonal patterns cannot be ruled out.

## ANALYSIS AND FINDINGS

Definitions agreed with the client:

- **Lapsed:** customers who ordered in August but did not order in September
- **Declining:** customers who ordered in both months but September order was less than half of August order
- **Active:** everyone else.

**1. 11 customers are slipping away, costing KES 1,381,800 per month.**

![customers_at_risk](charts/1_at_risk_customers.png)

They spent KES 1,497,400 in August and KES 115,600 in September. 8 placed no September order while 3 cut spend by more than half. Call the 8 lapsed accounts this week, prioritize the largest.

**2. Revenue fell only 2.5%, but three customers now hold 62% of it.** 

![top_3_customers](charts/2_revenue_by_customer.png)

Kamau Stores, Hassan Traders and Onyango Mini-Mart now hold 62% of September revenue, up from 39% in August. Losing Kamau Stores alone (KES 1,511,500 in September) would cost more than the KES 1,381,800 lost from the 11 at-risk customers combined, and losing either of the other two would cost about 70 to 75% as much.

**3. 3 customers are growing, adding +KES 1,043,250 vs August**

![Growing_customers](charts/3_growing_customers.png)

Kamau Stores accounts for KES 821,900 of that.

## Streamlit Dashboard

The dashboard:

1. Accepts an Orders CSV upload for analysing later months
2. Filters the orders by county and/or date
3. Downloads filtered data
4. Shows the key charts (Revenue trend, growing customers, customers at risk)

**Expected CSV columns:** [order_date, order_no, customer, county, product, qty, unit_price, is_return, revenue]

## Setup

```bash
pip install -r requirements.txt
```

## Usage

Run from the project's folder, in this order:

```
python audit_script.py
python data_cleaning_pipeline.py
python pivot.py
python -m streamlit run app.py
```

## Files

| File/folder | Contents |
|---|---|
| `charts/` |  3 PNG charts: `1_at_risk_customers.png`, `2_revenue_by_customer.png`, `3_growing_customers.png` |
| `data/clean/` | Cleaned data and log: `clean_orders.xlsx`, `orders_clean.csv`, `cleaning_log.csv` |
| `data/raw/` | Client's raw data: `otieno_orders_practice.xlsx` |
| `output/` | At-risk customers list: `at_risk_customers.xlsx` |
| `app.py` | Streamlit dashboard |
| `audit_script.py` | Checking for errors in the raw file |
| `data_cleaning_pipeline.py` | Cleans raw data and logs each step |
| `pivot.py` | Builds the analysis and charts | 

## Tech Stack

Python, Streamlit, Altair, pandas, openpyxl
