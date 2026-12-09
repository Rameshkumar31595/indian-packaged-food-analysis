import duckdb

con = duckdb.connect()

con.execute("""
COPY (
    SELECT *
    FROM read_csv('en.openfoodfacts.org.products.csv.gz', delim='\t', quote='', all_varchar=true, ignore_errors=true)
    WHERE countries_tags LIKE '%en:india%'
) TO 'india_products.csv' (HEADER, DELIMITER ',')
""")

n = con.execute("SELECT count(*) FROM read_csv('india_products.csv')").fetchone()[0]
print("Indian products saved:", n)