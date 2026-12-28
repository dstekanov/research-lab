"""Secondary grid and retry interpretation check with identical random streams per cell."""
import check as c
targets=("low","central","high","null")
padded={int(b/p["padded_if_retry_fraction_of_calls"]) for b in c.cfg["budgets"] for p in c.prices}
all_grid=padded|c.extended|c.affordable
cells=[]
for idx,sc in enumerate(c.cfg["scenarios"]):
    already=c.extended|c.affordable if sc in targets else c.base|{1536,2048,3072,4096,8192}
    for n in sorted(all_grid-already):
        c.timer()
        cells.append(c.decision(sc,idx,n))
c.put("supplemental",cells)
with (c.out/"synthetic.csv").open() as f:
    cells+=list(c.csv.DictReader(f))
checks=[]
for sc in targets:
    field="exclude" if sc=="null" else "advance"
    for threshold in (.8,.9):
        grid=sorted([row for row in cells if row["scenario"]==sc and int(row["N"]) in (padded|c.extended)],key=lambda row:int(row["N"]))
        j=next(idx for idx,row in enumerate(grid) if float(row[field+"_minus2se"])>=threshold)
        checks.append(dict(scenario=sc,p=threshold,prev_N=grid[j-1]["N"],prev_rate=grid[j-1][field],
                           N=grid[j]["N"],rate=grid[j][field],minus2se=grid[j][field+"_minus2se"]))
c.put("padded",checks)
print(len(cells),c.time.process_time()-c.start)
