-- Indian packaged food project: SQL stage (PostgreSQL)
-- Source table: products, loaded from india_final.csv (25,778 rows, 22 columns)
-- Rule followed throughout: every figure prints its own n, because 62% of the rows
-- have no sugar value and 80% have no Nutri-Score grade.

-- ---------------------------------------------------------------------------
-- LOAD (run once per machine; the path is local)
-- ---------------------------------------------------------------------------
-- CREATE TABLE products (
--   code text,
--   product_name text,
--   brands text,
--   quantity text,
--   serving_size text,
--   main_category_en text,
--   pnns_groups_1 text,
--   pnns_groups_2 text,
--   nutriscore_grade text,
--   "energy-kcal_100g" numeric,
--   fat_100g numeric,
--   "saturated-fat_100g" numeric,
--   carbohydrates_100g numeric,
--   sugars_100g numeric,
--   proteins_100g numeric,
--   salt_100g numeric,
--   additives_n numeric,
--   ingredients_text text,
--   allergens_en text,
--   created_datetime text,
--   countries_tags text,
--   check_flag boolean
-- );
--
-- COPY products FROM 'C:\Users\Public\india_final.csv'
--   WITH (FORMAT csv, HEADER true, ENCODING 'UTF8');
-- Expected: COPY 25778

-- ---------------------------------------------------------------------------
-- 1. Median sugar per food group
--    Recomputes the pandas stage: 47.8, 32.4, 10.9, 5.1, 3.6, 3.4, 1.7
-- ---------------------------------------------------------------------------
SELECT
  pnns_groups_1,
  count(sugars_100g) AS n,
  round(percentile_cont(0.5) WITHIN GROUP (ORDER BY sugars_100g)::numeric, 1) AS median_sugar
FROM products
GROUP BY pnns_groups_1
ORDER BY median_sugar DESC NULLS LAST;

-- ---------------------------------------------------------------------------
-- 2. Median salt per food group
--    Recomputes the pandas stage: 1.59, 0.62, 0.34, 0.12, 0.08, 0.05, 0.01
--    (0.01 rounding differences are Postgres rounding half up, pandas rounding
--     half to even, e.g. 0.625 -> 0.63 vs 0.62)
-- ---------------------------------------------------------------------------
SELECT
  pnns_groups_1,
  count(salt_100g) AS n,
  round(percentile_cont(0.5) WITHIN GROUP (ORDER BY salt_100g)::numeric, 2) AS median_salt
FROM products
GROUP BY pnns_groups_1
ORDER BY median_salt DESC NULLS LAST;

-- ---------------------------------------------------------------------------
-- 3. Sugar and salt per Nutri-Score grade
--    Rated products only: a 647, b 484, c 882, d 923, e 2458
-- ---------------------------------------------------------------------------
SELECT
  nutriscore_grade,
  count(*) AS products,
  count(sugars_100g) AS n_sugar,
  round(percentile_cont(0.5) WITHIN GROUP (ORDER BY sugars_100g)::numeric, 2) AS median_sugar,
  round(percentile_cont(0.5) WITHIN GROUP (ORDER BY salt_100g)::numeric, 2) AS median_salt
FROM products
WHERE nutriscore_grade IS NOT NULL
GROUP BY nutriscore_grade
ORDER BY nutriscore_grade;

-- ---------------------------------------------------------------------------
-- 4. Highest sugar products, converted to teaspoons (4 g = 1 teaspoon)
--    Sorted output is dominated by sugar and jaggery themselves: an ingredient
--    list, not an insight. Kept as a sanity check on the conversion.
-- ---------------------------------------------------------------------------
SELECT
  product_name,
  brands,
  pnns_groups_1,
  round(sugars_100g::numeric, 1) AS sugar_per_100g,
  round((sugars_100g / 4)::numeric, 1) AS teaspoons_per_100g
FROM products
WHERE sugars_100g IS NOT NULL
  AND product_name IS NOT NULL
ORDER BY sugars_100g DESC
LIMIT 15;

-- ---------------------------------------------------------------------------
-- 5. Lower-sugar swaps inside the same shelf category
--    Self-join on main_category_en: compare a product only with products from
--    the same category that carry less sugar. pnns_groups_2 is too wide here
--    (it files instant noodles under Cereals).
-- ---------------------------------------------------------------------------
SELECT
  p.product_name,
  p.sugars_100g AS original_sugar,
  s.product_name AS swap,
  s.sugars_100g AS swap_sugar
FROM products p
JOIN products s
  ON s.main_category_en = p.main_category_en
WHERE p.product_name ILIKE '%maggi%noodles%'
  AND p.sugars_100g IS NOT NULL
  AND s.sugars_100g IS NOT NULL
  AND s.sugars_100g < p.sugars_100g
ORDER BY p.product_name, s.sugars_100g
LIMIT 20;

-- ---------------------------------------------------------------------------
-- 6. products_scored: the view Power BI reads
--    Teaspoon maths and traffic-light verdicts defined once.
--    Thresholds: UK FSA traffic lights (sugar high > 22.5 g/100 g, low <= 5;
--    salt high > 1.5 g/100 g, low <= 0.3). 1 teaspoon sugar = 4 g,
--    1 teaspoon salt = 5.7 g.
-- ---------------------------------------------------------------------------
CREATE OR REPLACE VIEW products_scored AS
SELECT
  code,
  product_name,
  brands,
  main_category_en,
  pnns_groups_1,
  pnns_groups_2,
  nutriscore_grade,
  sugars_100g,
  salt_100g,
  fat_100g,
  "saturated-fat_100g",
  carbohydrates_100g,
  proteins_100g,
  round((sugars_100g / 4)::numeric, 1) AS teaspoons_sugar,
  round((salt_100g / 5.7)::numeric, 2) AS teaspoons_salt,
  CASE
    WHEN sugars_100g IS NULL THEN 'unknown'
    WHEN sugars_100g > 22.5 THEN 'high'
    WHEN sugars_100g <= 5 THEN 'low'
    ELSE 'medium'
  END AS sugar_level,
  CASE
    WHEN salt_100g IS NULL THEN 'unknown'
    WHEN salt_100g > 1.5 THEN 'high'
    WHEN salt_100g <= 0.3 THEN 'low'
    ELSE 'medium'
  END AS salt_level
FROM products;

-- 7. How the table splits by sugar level
--    unknown 15,855, low 4,488, medium 3,040, high 2,395 (sums to 25,778)
SELECT
  sugar_level,
  count(*) AS products
FROM products_scored
GROUP BY sugar_level
ORDER BY products DESC;
