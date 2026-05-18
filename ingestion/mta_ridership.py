import duckdb

con = duckdb.connect("data/nyc_mobility.duckdb")
# df is the cleaned DataFrame you pulled and cast
con.execute("CREATE OR REPLACE TABLE raw_mta_ridership AS SELECT * FROM df")
con.close()
