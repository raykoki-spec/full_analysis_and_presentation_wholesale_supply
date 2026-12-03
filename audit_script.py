import pandas as pd

xl = pd.ExcelFile("data/raw/otieno_orders_practice.xlsx")
print("Sheets:", xl.sheet_names)
raw = pd.read_excel(xl, sheet_name="Orders", skiprows=2)   # 2 title rows sit above the header
print("Shape:", raw.shape)
print(raw.head(3).to_string())

print("===Audit Results===")

def audit(df):
    print("Fully blank rows:  ", df.isna().all(axis=1).sum())
    print("Duplicate rows:    ", df.dropna(how="all").duplicated().sum())
    print("Missing county:    ", df["County"].isna().sum() - df.isna().all(axis=1).sum())
    print("County spellings:  ", df["County"].nunique())
    print("Price stored as text:", df["Unit Price"].apply(lambda v: isinstance(v, str)).sum())
    print("Negative quantities:", (pd.to_numeric(df["Qty"], errors="coerce") < 0).sum())
    
    raw = df["County"].dropna()
    clean = raw.str.strip().str.lower()
    print(f"  {raw.nunique()} different raw spellings, {clean.nunique()} after trim + lowercase")
    print("  All raw values and how often they appear:")
    for value, n in raw.value_counts().items():
        print(f"     {n:>6}  {value!r}")
    print("  Look for abbreviations (nrb, msa) and places that are really the same county.")


audit(raw)



# Client data file 
"""
otieno-churn-analysis/
  data/
    raw/            # client's original file, never edited, never pushed to a public repo
    clean/          # orders_clean.csv + cleaning_log.csv
  clean.py          # today's pipeline
  data_quality_note.md
  README.md"""