import duckdb

con = duckdb.connect('zippto.duckdb')

for sql_file in ['sql/02_answers.sql', 'sql/03_experiment.sql']:
    print(f"\n==================== {sql_file} ====================")
    with open(sql_file, 'r', encoding='utf-8') as f:
        queries = f.read().split(';')
    for i, q in enumerate(queries, 1):
        if q.strip():
            res = con.sql(q)
            if res is not None:
                print(f"\n--- Query {i} ---")
                print(res)
