"""Audit every historic live backup against the frozen final run archives."""
from pathlib import Path
import subprocess,io,zipfile,json,hashlib,csv
P=Path(__file__).resolve().parent
def git(*args):return subprocess.check_output(['git',*args])
rev=git('rev-parse','origin/main').decode().strip()
records=git('log',rev,'--format=%H','--raw','--no-abbrev','--no-renames','--','live/').decode().splitlines()
seen=set(); audit=[]; commit=''
final={}
for f in (P.parent/'raw').glob('*.zip'):
 with zipfile.ZipFile(f) as z:
  n=next(n for n in z.namelist() if n.endswith('.csv'))
  final[n]=z.read(n)
for line in records:
 if not line:continue
 if not line.startswith(':'):
  commit=line.strip();continue
 fields,path=line.split('\t',1);sha=fields.split()[3]
 if not path.endswith('/snapshot.zip') or set(sha)=={'0'} or (path,sha) in seen:continue
 seen.add((path,sha))
 with zipfile.ZipFile(io.BytesIO(git('cat-file','blob',sha))) as z:
  n=next(n for n in z.namelist() if n.endswith('.csv'))
  m=json.loads(z.read(n+'.json')); raw=z.read(n)
  simulated=bool(m.get('simulated')) or n.startswith('SIMULATED')
  prefix=None if simulated else n in final and final[n].startswith(raw)
  audit.append(dict(commit=commit,blob=sha,path=path,filename=n,simulated=simulated,rows=raw.count(b'\n')-1,bytes=len(raw),covered_by_frozen_archive=prefix,sha256=hashlib.sha256(raw).hexdigest()))
with (P/'data/github_snapshot_history.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(audit[0]));w.writeheader();w.writerows(audit)
real=[r for r in audit if not r['simulated']]
report={'audited_ref':rev,'unique_snapshots':len(audit),'real_snapshots':len(real),'synthetic_snapshots':len(audit)-len(real),'real_filenames':sorted(set(r['filename'] for r in real)),'all_historical_real_csvs_exact_prefix_of_frozen_file':all(r['covered_by_frozen_archive'] for r in real),'uncovered':[r for r in real if not r['covered_by_frozen_archive']]}
(P/'data/github_history_audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
