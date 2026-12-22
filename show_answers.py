import duckdb, glob, os
import subprocess, sys
subprocess.run([sys.executable, "run.py", "sql/01_clean.sql", "sql/02_answers.sql", "sql/03_experiment.sql"], check=True)

con = duckdb.connect("zippto.duckdb", read_only=True)
os.makedirs("report", exist_ok=True)
out = []

for path in sorted(glob.glob("sql/q*.sql")):
    name = os.path.basename(path)
    df = con.execute(open(path).read()).df()
    print(f"\n=== {name} ===\n{df.to_string(index=False)}")
    out.append(f"### {name}\n\n{df.to_markdown(index=False)}\n")

open("report/answer_table.md", "w").write("\n".join(out))

# sanity checks
assert con.execute("select count(*) from orders_clean").fetchone()[0] == 316981
assert con.execute("select count(*) from fact where since_launch").fetchone()[0] == 173726
print("\nSanity checks passed. Saved report/answer_table.md")
