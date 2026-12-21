import duckdb,sys
con=duckdb.connect('zippto.duckdb')
for f in sys.argv[1:]:
    con.execute(open(f).read())
