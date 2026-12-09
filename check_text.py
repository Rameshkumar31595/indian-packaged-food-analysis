import pandas as pd

df = pd.read_csv("india_clean.csv")

print("Columns:", list(df.columns))

print("\nNutri-Score values:")
print(df["nutriscore_grade"].value_counts(dropna=False))

print("\nTop 15 brands:")
print(df["brands"].value_counts().head(15))

print("\nEmpty product names:", df["product_name"].isna().sum())