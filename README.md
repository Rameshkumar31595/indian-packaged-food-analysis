# indian-packaged-food-analysis

Analysis of Indian packaged food products using Open Food Facts India data (Python, pandas, DuckDB, SQL).

## Status

Data extraction, cleaning and a first summary analysis (sugar and salt by food group and by Nutri-Score grade) are done, and the SQL stage now runs the same analysis in PostgreSQL. A Power BI dashboard is next.

## Data source

Product data comes from Open Food Facts. Open Food Facts data is available under the Open Database License (ODbL) v1.0, and individual contents are under the Database Contents License. Source: Open Food Facts contributors.

The data files are not stored in this repository (they are large). Download en.openfoodfacts.org.products.csv.gz from https://world.openfoodfacts.org/data into the project folder, then run the scripts in the order below.

## Pipeline

1. extract.py: uses DuckDB to read the 211-column export and keep products whose countries_tags include en:india. Writes india_products.csv (26,645 products).
2. clean.py: keeps only rows where countries_tags is exactly en:india, selects 21 columns, and removes duplicate barcodes. About 870 products were excluded in total (26,645 to 25,778). Writes india_step_a.csv.
3. check_values.py, then clean_values.py: the check script counts impossible values. The clean script blanks nutrient values above 100 g per 100 g and energy above 900 kcal per 100 g, and flags products where sugar is higher than carbohydrates. Writes india_clean.csv.
4. check_text.py, then clean_text.py: the check script inspects Nutri-Score, brands and product names. The clean script keeps only valid Nutri-Score grades (a to e) and leaves the rest empty. Writes india_final.csv.
5. verification.py: prints the shape of india_final.csv.
6. analyze.py: the summary tables and the charts below.

load.py is an early practice script (loads the first 300,000 rows of the raw file and counts Indian products). It is not part of the pipeline.

The SQL stage is not a Python script. It lives in sql/food_analysis.sql and is described under SQL analysis below.

## Data after cleaning

- india_final.csv: 25,778 India products, 22 columns (21 selected columns plus the sugar-over-carbs flag).
- 8,670 products have all 6 nutrition values (energy, fat, carbohydrates, sugars, proteins, salt).
- 63 products have more sugar than carbohydrates and are flagged.
- 5,394 products (about 21%) have a valid Nutri-Score grade: e 2,458, d 923, c 882, a 647, b 484.
- 3,319 products have no product name and were kept.
- Sugars have a value for 9,923 products and salt for 9,274.

## Missing data

Each nutrition column is missing for roughly 57 to 65% of products. The missing values appear to depend on the food group, but this was not tested, so treat it as a limitation and not a proven pattern. Nothing was imputed. Missing values stay empty and are skipped in each calculation. Each result below shows how many products it is based on.

## Findings

All figures are medians per 100 g. "n" is the number of products with a value for that metric, so each median is based on a different set of products.

Food group. Only products with a real food group (pnns_groups_1) are used: 8,007 of 25,778. 16,659 products have group "unknown" and 1,112 have no group at all, so both are excluded. Groups with fewer than 100 products with a value are left out of the charts.

Sugar by food group (sugar_by_group.png):

| Food group | Median sugar (g) | n |
|---|---|---|
| Fruits and vegetables | 47.8 | 203 |
| Sugary snacks | 32.4 | 1,265 |
| Beverages | 10.9 | 734 |
| Milk and dairy products | 5.1 | 603 |
| Salty snacks | 3.6 | 418 |
| Cereals and potatoes | 3.4 | 1,227 |
| Fat and sauces | 1.7 | 383 |

The 15 highest-sugar products checked in Fruits and vegetables were mostly dried fruit (dates, cranberries, raisins). Only those 15 were looked at. This does not explain the group median of 47.8 and should not be generalised to fresh produce.

Salt by food group (salt_by_group.png):

| Food group | Median salt (g) | n |
|---|---|---|
| Salty snacks | 1.59 | 398 |
| Cereals and potatoes | 0.62 | 1,170 |
| Sugary snacks | 0.34 | 1,127 |
| Milk and dairy products | 0.12 | 588 |
| Fat and sauces | 0.08 | 355 |
| Beverages | 0.05 | 706 |
| Fruits and vegetables | 0.01 | 193 |

Nutri-Score grade (sugar_by_grade.png). 5,394 products have a valid grade (about 21% of 25,778). Sugar and salt are counted only among rated products that also have that value, so n is lower than the rated count:

| Grade | Rated products | Median sugar (g) | n with sugar | Median salt (g) | n with salt |
|---|---|---|---|---|---|
| a | 647 | 1.60 | 527 | 0.04 | 531 |
| b | 484 | 2.49 | 432 | 0.08 | 439 |
| c | 882 | 5.10 | 853 | 0.15 | 858 |
| d | 923 | 10.65 | 894 | 0.37 | 896 |
| e | 2,458 | 14.50 | 2,427 | 0.59 | 2,298 |

Median sugar and salt rise as the grade gets worse. Grades exist for only about one in five products, so this describes rated products, not all Indian packaged food.

## SQL analysis

The SQL stage runs in PostgreSQL 18 on a database called food_project. sql/food_analysis.sql creates the products table (22 columns), loads india_final.csv with COPY (25,778 rows) and runs the queries below. The table and the COPY command are commented out in the file, because the file path is local to the machine.

1. Median sugar and median salt per food group, with percentile_cont. These recompute the pandas medians and match them: sugar 47.8, 32.4, 10.9, 5.1, 3.6, 3.4, 1.7 and salt 1.59, 0.62, 0.34, 0.12, 0.08, 0.05, 0.01. Salt can differ by 0.01 from the pandas table because Postgres rounds half up and pandas rounds half to even.
2. Sugar and salt per Nutri-Score grade for rated products only (a 647, b 484, c 882, d 923, e 2,458). Median sugar is 1.60, 2.49, 5.10, 10.65 and 14.50 g, the same as the pandas table.
3. The highest-sugar products in teaspoons (4 g of sugar is 1 teaspoon). Sugar and jaggery sit at the top of this list, so it is a check on the conversion rather than a finding.
4. A first swaps query: a self-join on main_category_en compares a product only with products from the same category that have less sugar. pnns_groups_2 is too wide for this, because it files instant noodles under Cereals.
5. products_scored, one view that defines the teaspoon values (4 g of sugar, 5.7 g of salt) and a UK FSA traffic-light level for each product, so the next stage does not repeat the maths. Sugar is high above 22.5 g per 100 g and low at 5 g or less; salt is high above 1.5 g and low at 0.3 g or less. A product with no value is marked unknown. By sugar level the 25,778 products are unknown 15,855, low 4,488, medium 3,040 and high 2,395.

## Limitations

- Open Food Facts is crowd-sourced, so coverage and accuracy vary by product.
- Most products have no usable food group, and many have missing nutrition values. Results describe the products that have the data, and the pattern of what is missing is not explained.

## Next

- Nutri-Score based healthier swaps (the SQL stage has a first version that compares sugar within the same category)
- Power BI dashboard
