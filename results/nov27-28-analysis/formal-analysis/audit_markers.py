"""Audit all committed real November 27–28 acquisition backup blobs for event markers."""
import csv, subprocess, zipfile, io, json
from pathlib import Path
F=Path(__file__).resolve().parent
rows=list(csv.DictReader((F.parent/'legacy/data/github_snapshot_history.csv').open()))
names=set();found=[];checked=0;missing=[]
with subprocess.Popen(['git','cat-file','--batch'],cwd=F,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
    for r in rows:
        if r['simulated']!='False' or r['blob'] in names:continue
        names.add(r['blob'])
        p.stdin.write((r['blob']+'\n').encode());p.stdin.flush()
        header=p.stdout.readline().split()
        if len(header)!=3:
            missing.append(r['blob']);continue
        z=p.stdout.read(int(header[2]));p.stdout.read(1);checked+=1
        with zipfile.ZipFile(io.BytesIO(z)) as f:
            for n in f.namelist():
                if n.endswith('.events.jsonl'):
                    found.append(dict(blob=r['blob'],filename=n,events=f.read(n).decode(errors='replace')))
    p.stdin.close()
out=dict(real_snapshot_blobs_checked=checked,missing=missing,marker_files=found)
(F/'event_marker_audit.json').write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
