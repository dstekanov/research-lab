"""In-memory deterministic replay of all primary cells after refactoring."""
import check as c
with (c.out/"synthetic.csv").open() as f:
    rows=list(c.csv.DictReader(f))
for row in rows:
    c.timer()
    i=list(c.cfg["scenarios"]).index(row["scenario"])
    recomputed=c.decision(row["scenario"],i,int(row["N"]))
    assert row=={k:str(v) for k,v in recomputed.items()}
with (c.out/"rates.csv").open() as f:
    assert list(c.csv.DictReader(f))==[{k:str(v) for k,v in r.items()} for r in c.rates()]
print("verified",len(rows),"cells",c.time.process_time()-c.start)
