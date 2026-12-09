import pandas as pd

df = pd.read_csv("india_products.csv", low_memory=False)

keep = [
    "code", "product_name", "brands", "quantity", "serving_size",
    "main_category_en", "pnns_groups_1", "pnns_groups_2", "nutriscore_grade",
    "energy-kcal_100g", "fat_100g", "saturated-fat_100g",
    "carbohydrates_100g", "sugars_100g", "proteins_100g", "salt_100g",
    "additives_n", "ingredients_text", "allergens_en", "created_datetime",
    "countries_tags",
]

df = df[df["countries_tags"] == "en:india"][keep]
print("After India-only:", df.shape)

before = len(df)
df = df.drop_duplicates(subset="code")
print("Duplicate codes removed:", before - len(df))

df.to_csv("india_step_a.csv", index=False)