import csv,io,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
def write(path,body):
    if '--check' in sys.argv:
        assert path.read_bytes()==body.encode(),path
    else:
        path.write_text(body)
def save(name,rows):
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:float(f'{v:.11g}') if isinstance(v,float) else v for k,v in row.items()})
    write(BASE/'tables'/(name+'.csv'),buf.getvalue())
def read(name):
    with (BASE/'tables'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
