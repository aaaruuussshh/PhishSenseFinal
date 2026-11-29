"""Read-only catalog checks against verified corpus counts and schema contracts."""
import json
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parents[1]
path = root / 'database/phishsense_urls.sqlite3'
with sqlite3.connect(path.as_uri() + '?mode=ro', uri=True) as db:
    counts = dict(db.execute("SELECT classification,count(*) FROM observations o JOIN source_files s ON s.id=o.source_file_id WHERE s.path LIKE 'data/raw/%' GROUP BY classification"))
    assert counts == {'phishing': 100945, 'legitimate': 134850}, counts
    assert db.execute('SELECT count(*) FROM observations').fetchone()[0] == db.execute('SELECT sum(imported_rows) FROM source_files').fetchone()[0]
    assert db.execute('SELECT count(*) FROM rejected_records').fetchone()[0] == db.execute('SELECT sum(rejected_rows) FROM source_files').fetchone()[0]
    assert db.execute("SELECT count(*) FROM observations WHERE source_name='Tranco' AND classification!='benign_proxy'").fetchone()[0] == 0
    assert db.execute("SELECT count(*) FROM observations WHERE source_name LIKE 'tranco%' AND classification!='benign_proxy'").fetchone()[0] == 0
    assert not db.execute('SELECT id FROM conflicting_urls INTERSECT SELECT id FROM legitimate_urls').fetchall()
    assert not db.execute('SELECT id FROM conflicting_urls INTERSECT SELECT id FROM phishing_urls').fetchall()
    assert db.execute('SELECT count(*) FROM url_labels').fetchone()[0] == db.execute('SELECT count(*) FROM urls').fetchone()[0]
    print(json.dumps({'phiusiil_label_mapping': counts, 'source_row_accounting': 'passed',
        'tranco_proxy_separation': 'passed', 'conflict_separation': 'passed',
        'catalog_bytes': path.stat().st_size}, indent=2))
