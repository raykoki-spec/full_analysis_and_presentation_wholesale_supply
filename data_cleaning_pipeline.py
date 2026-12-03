import pandas as pd

xl = pd.ExcelFile("data/raw/otieno_orders_practice.xlsx")

raw = pd.read_excel(xl, sheet_name="Orders", skiprows=2)   # 2 title rows sit above the header

decisions = []

def log(step, rows_before, rows_after, why):
    decisions.append({"step": step, "rows_before": rows_before, "rows_after": rows_after, "why": why})

def clean(df):
    df["County"] = df["County"].str.lower().str.strip()
    n = len(df)
    df = df.dropna(how="all")
    log("Drop blank rows", n, len(df), "Empty spacer rows in the Excel file"); n = len(df)

    df = df.drop_duplicates()  
    log("Drop exact duplicates", n, len(df), "Same order number, date and amount entered twice"); n = len(df)
    
    df.columns = ["order_date", "order_no", "customer", "county", "product", "qty", "unit_price"]

    county_fixes = {
        "nrb": "nairobi",
        "nkr": "nakuru",
        "msa": "mombasa",
        "ksm": "kisumu",
        "eldoret": "uasin gishu"
    }
    df["county"] = df["county"].str.strip().str.lower().replace(county_fixes).str.title().fillna("Unknown")

    log("Standardise county", n, len(df), "17 spellings reduced to 10 counties; blanks set to Unknown")

    df["customer"] = df["customer"].str.strip().fillna("Walk-in Customer")
        
    df["order_date"] =  pd.to_datetime(df["order_date"], dayfirst=True)
    df["unit_price"] = (df["unit_price"].astype(str)
        .str.replace(r"[^\d.]", "", regex=True)
        .replace("", None)
        .astype(float) # float handles NaN; int does not
    )
  
    df["order_date"] = pd.to_datetime(df["order_date"], dayfirst=True)

    df["order_no"] = df["order_no"].astype(int)

    df["is_return"] = df["qty"] < 0

    df["revenue"] = df["qty"] * df["unit_price"]
    log("Convert types, flag returns", n, len(df), "Prices to numbers; returns kept and flagged, not deleted")

    return df

clean_df = clean(raw.copy())

clean_df.to_excel("data/clean/clean_orders.xlsx", index=False)
print(pd.DataFrame(decisions).to_string(index=False))

print("Rows:", len(clean_df))
print("Orders:", clean_df["order_no"].nunique())
print("Customers:", clean_df["customer"].nunique())
print("Date range:", clean_df["order_date"].min().date(), "to", clean_df["order_date"].max().date())
print(f"Net revenue: KES {clean_df['revenue'].sum():,.0f}")
print("Counties:", sorted(clean_df["county"].unique()))
assert clean_df["order_no"].is_unique, "Duplicate order numbers remain"
clean_df.to_csv("data/clean/orders_clean.csv", index=False)
pd.DataFrame(decisions).to_csv("data/clean/cleaning_log.csv", index=False)

"""
Build two more the same way: 
at-risk revenue by county (Mombasa leads),
and each customer's share of September revenue (the top three hold 62%).
"""

## Milestone

"""
Milestone check from Day 31: 
by tonight the charts are done and the Week 5 Streamlit dashboard is 
reading orders_clean.csv and deployed. Send the client a two-line progress update.
"""