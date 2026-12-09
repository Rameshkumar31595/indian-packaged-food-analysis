import pandas as pd

df = pd.read_csv("india_clean.csv")

real = ["a", "b", "c", "d", "e"]
df.loc[~df["nutriscore_grade"].isin(real), "nutriscore_grade"] = None

print(df["nutriscore_grade"].value_counts(dropna=False))

df.to_csv("india_final.csv", index=False)
print("Saved india_final.csv")