import pandas as pd

df = pd.read_csv("india_step_a.csv", low_memory=False)

grams_cols = ["fat_100g", "saturated-fat_100g", "carbohydrates_100g",
              "sugars_100g", "proteins_100g", "salt_100g"]

for col in grams_cols:
    df.loc[df[col] > 100, col] = None

df.loc[df["energy-kcal_100g"] > 900, "energy-kcal_100g"] = None

df["check_flag"] = df["sugars_100g"] > df["carbohydrates_100g"]
print("Sugar more than carbs (flagged):", df["check_flag"].sum())

main = ["energy-kcal_100g", "fat_100g", "carbohydrates_100g",
        "sugars_100g", "proteins_100g", "salt_100g"]
print("Products with all 6 nutrition values:", df[main].notna().all(axis=1).sum())

df.to_csv("india_clean.csv", index=False)