import pandas as pd

df = pd.read_csv("india_step_a.csv", low_memory=False)

grams_cols = ["fat_100g", "saturated-fat_100g", "carbohydrates_100g",
              "sugars_100g", "proteins_100g", "salt_100g"]

for col in grams_cols:
    too_high = (df[col] > 100).sum()
    negative = (df[col] < 0).sum()
    empty = df[col].isna().sum()
    print(col, "| above 100:", too_high, "| negative:", negative, "| empty:", empty)

kcal = "energy-kcal_100g"
print(kcal, "| above 900:", (df[kcal] > 900).sum(),
      "| negative:", (df[kcal] < 0).sum(),
      "| empty:", df[kcal].isna().sum())

print(df.head(1))