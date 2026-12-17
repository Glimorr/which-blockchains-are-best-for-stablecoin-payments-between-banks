"""Verify the committed release and reconstruct archived results without altering it."""
from pathlib import Path
import csv, hashlib, json, shutil, subprocess, sys, tempfile

ROOT=Path(__file__).resolve().parents[1]
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def manifest():
    count=0
    for line in (ROOT/'MANIFEST.sha256').read_text().splitlines():
        expected, name=line.split('  ',1)
        path=(ROOT/name).resolve()
        assert path.is_relative_to(ROOT) and path.is_file(), name
        assert sha(path)==expected, f"Integrity mismatch: {name}"
        count+=1
    return count
def csv_rows(path):
    with path.open(newline='') as f:
        return sorted(tuple(sorted(row.items())) for row in csv.DictReader(f))
def js(path):
    return json.loads(path.read_text())
def main():
    count=manifest()
    print(f"PASS: {count} committed files match the release manifest.",flush=True)
    expected_csv=csv_rows(ROOT/'data/verified-observations.csv')
    expected_audit=js(ROOT/'data/offline-audit.json')
    expected_supplement=js(ROOT/'final-checks/supplemental-audit.json')
    with tempfile.TemporaryDirectory(prefix='stablecoin-reproduction-') as td:
        dest=Path(td)
        for name in ('research','data','evidence','final-checks','figures'):
            shutil.copytree(ROOT/name,dest/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        for name in ('README.md','CLAIMS_AND_EVIDENCE.md','RESEARCH_PROTOCOL.md','requirements.txt'):
            shutil.copy2(ROOT/name,dest/name)
        for script in ('audit.py','final_check.py','audit_supplemental.py'):
            subprocess.run([sys.executable,'-B',str(dest/'research'/script)],cwd=dest,check=True)
        assert csv_rows(dest/'data/verified-observations.csv')==expected_csv
        assert js(dest/'data/offline-audit.json')==expected_audit
        assert js(dest/'final-checks/supplemental-audit.json')==expected_supplement
    index=csv_rows(ROOT/'data/complete-observation-index.csv')
    assert len(index)==33
    ids=[(dict(x)['network'],dict(x)['identifier']) for x in index]
    assert len(set(ids))==33
    # Check released video bytes against the capture validation report, not only manifest.
    clips=js(ROOT/'native-60fps/logs/native-60-encoding-validation.json')
    assert len(clips)==14
    for r in clips:
        assert r['pass'] and r['resolution']==[2560,1440] and r['output_fps']==60
        assert r['missed_ticks']==0 and r['raw_frame_count']==r['decoded_output_frames']
        assert sha(ROOT/'native-60fps/recordings'/r['file'])==r['sha256']
    assert manifest()==count
    print("PASS: reconstructed outputs match committed records; 33 unique public observations, 14 footage hashes; release unchanged.")
    print("Scope: archived verification only; fresh RPC checks are a separate operation. No claim of independent consensus or legal finality.")
if __name__=='__main__':
    main()
