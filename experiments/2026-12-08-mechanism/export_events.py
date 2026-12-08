"""Retain analysis-required activity tables only, with no environment/process metadata."""
from pathlib import Path
import argparse
import hashlib
import json
import sqlite3

def export(source,target):
    assert not target.exists(),target
    src=sqlite3.connect(source); src.row_factory=sqlite3.Row
    dst=sqlite3.connect(target)
    tables=['NVTX_EVENTS','CUPTI_ACTIVITY_KIND_KERNEL','CUPTI_ACTIVITY_KIND_MEMCPY',
            'CUPTI_ACTIVITY_KIND_MEMSET','CUPTI_ACTIVITY_KIND_RUNTIME','CUPTI_ACTIVITY_KIND_DRIVER']
    available={r[0] for r in src.execute("select name from sqlite_master where type='table'")}
    ids=set(); counts={}
    strings={r[0]:r[1] for r in src.execute('select id,value from StringIds')}
    for table in tables:
        if table not in available: continue
        schema=src.execute("select sql from sqlite_master where name=?",(table,)).fetchone()[0]
        dst.execute(schema)
        rows=[dict(r) for r in src.execute(f'SELECT * FROM "{table}"')]
        if table=='NVTX_EVENTS':
            rows=[r for r in rows if (r.get('text') or strings.get(r.get('textId'),'')).startswith(('full_step|','operator|','module|'))]
        for r in rows:
            for key in ('textId','shortName','demangledName','mangledName','nameId'):
                if r.get(key) in strings: ids.add(r[key])
        if rows:
            dst.executemany(f'INSERT INTO "{table}" VALUES ('+','.join('?' for _ in rows[0])+')',
                            [list(r.values()) for r in rows])
        counts[table]=len(rows)
    schema=src.execute("select sql from sqlite_master where name='StringIds'").fetchone()[0]
    dst.execute(schema)
    dst.executemany('INSERT INTO StringIds VALUES (?,?)',[(i,strings[i]) for i in sorted(ids)])
    dst.commit(); dst.execute('VACUUM'); dst.close(); src.close()
    report={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'export_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
            'retained_tables':counts,'retained_strings':len(ids),
            'scope':'Exact original CUDA activity rows and selected experiment NVTX ranges; no process/environment metadata. Used name IDs only.'}
    target.with_suffix('.manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('source',type=Path); parser.add_argument('target',type=Path)
    args=parser.parse_args(); export(args.source,args.target)
