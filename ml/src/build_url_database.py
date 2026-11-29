"""Build a provenance-preserving SQLite catalog. No network or training calls."""
import csv
import gzip
import hashlib
import io
import json
import sqlite3
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from .url_normalizer_v2 import normalize_url

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'database'
TARGET = OUTPUT / 'phishsense_urls.sqlite3'


def main():
    OUTPUT.mkdir(exist_ok=True)
    if TARGET.exists():
        raise FileExistsError('Catalog already exists; preserve it and use a new version for another import.')
    staging = OUTPUT / 'phishsense_urls.building.sqlite3'
    if staging.exists():
        raise FileExistsError('A prior staging database exists; inspect it before another build.')
    db = sqlite3.connect(staging)
    db.executescript('''
    PRAGMA foreign_keys=ON;
    CREATE TABLE catalog_info(key TEXT PRIMARY KEY, value TEXT NOT NULL);
    CREATE TABLE source_files(id INTEGER PRIMARY KEY, path TEXT UNIQUE NOT NULL,
        sha256 TEXT NOT NULL, bytes INTEGER NOT NULL, mapping TEXT NOT NULL,
        role TEXT NOT NULL, imported_rows INTEGER DEFAULT 0, rejected_rows INTEGER DEFAULT 0);
    CREATE TABLE urls(id INTEGER PRIMARY KEY, canonical_url TEXT UNIQUE NOT NULL, hostname TEXT NOT NULL);
    CREATE TABLE observations(id INTEGER PRIMARY KEY, url_id INTEGER NOT NULL REFERENCES urls(id),
        source_file_id INTEGER NOT NULL REFERENCES source_files(id), source_row INTEGER NOT NULL,
        original_url TEXT NOT NULL, original_label TEXT, classification TEXT NOT NULL
            CHECK(classification IN ('phishing','legitimate','benign_proxy')),
        source_name TEXT NOT NULL, split TEXT, source_role TEXT, label_semantics TEXT,
        UNIQUE(source_file_id,source_row));
    CREATE TABLE rejected_records(source_file_id INTEGER REFERENCES source_files(id),
        source_row INTEGER, original_url TEXT, reason TEXT);
    CREATE TABLE excluded_files(path TEXT PRIMARY KEY, reason TEXT NOT NULL);
    ''')
    db.executemany('INSERT INTO catalog_info VALUES (?,?)', [
        ('created_utc', datetime.now(timezone.utc).isoformat()),
        ('purpose', 'Research catalog only. No automatic training or deployment integration.'),
        ('normalization', 'Frozen ml.src.url_normalizer_v2; original URLs preserved in observations'),
        ('labels', 'Historical source labels, not a current safety verdict. Tranco remains benign_proxy.'),
        ('split_warning', 'Preserve per-version splits and external roles; never randomly train on this combined catalog.'),
    ])
    identities = {}
    def source(path, mapping, role):
        digest = hashlib.sha256()
        with path.open('rb') as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b''):
                digest.update(block)
        return db.execute('INSERT INTO source_files(path,sha256,bytes,mapping,role) VALUES (?,?,?,?,?)',
            (path.relative_to(ROOT).as_posix(), digest.hexdigest(), path.stat().st_size, mapping, role)).lastrowid

    def ingest(path, rows, mapping, role, default_source, split=None):
        sid = source(path, mapping, role)
        accepted = rejected = 0
        pending = []
        for line, raw, original_label, classification, name, semantics, row_role in rows:
            try:
                canonical = normalize_url(raw)
                if classification not in ('phishing', 'legitimate', 'benign_proxy'):
                    raise ValueError('Unrecognized source label')
            except (ValueError, TypeError) as exc:
                db.execute('INSERT INTO rejected_records VALUES (?,?,?,?)', (sid, line, raw, str(exc)))
                rejected += 1
                continue
            uid = identities.get(canonical)
            if uid is None:
                uid = db.execute('INSERT INTO urls(canonical_url,hostname) VALUES (?,?)',
                    (canonical, urlsplit(canonical).hostname or '')).lastrowid
                identities[canonical] = uid
            pending.append((uid, sid, line, raw, original_label, classification, name or default_source,
                            split, row_role or role, semantics))
            accepted += 1
            if len(pending) >= 5000:
                db.executemany('INSERT INTO observations(url_id,source_file_id,source_row,original_url,original_label,classification,source_name,split,source_role,label_semantics) VALUES (?,?,?,?,?,?,?,?,?,?)', pending)
                pending.clear()
        if pending:
            db.executemany('INSERT INTO observations(url_id,source_file_id,source_row,original_url,original_label,classification,source_name,split,source_role,label_semantics) VALUES (?,?,?,?,?,?,?,?,?,?)', pending)
        db.execute('UPDATE source_files SET imported_rows=?,rejected_rows=? WHERE id=?', (accepted, rejected, sid))
        db.commit()
        print(json.dumps({'source': path.name, 'imported': accepted, 'rejected': rejected}), flush=True)

    for path in sorted((ROOT / 'data').rglob('*.csv')):
        if path.name.endswith('_scores.csv'):
            db.execute('INSERT INTO excluded_files VALUES (?,?)', (path.relative_to(ROOT).as_posix(), 'Model predictions, not source labels. Original benchmark URLs imported separately.'))
            continue
        with path.open(encoding='utf-8-sig', newline='') as handle:
            reader = csv.DictReader(handle)
            columns = {c.lower(): c for c in reader.fieldnames or []}
            url_key = columns.get('canonical_url', columns.get('url'))
            if not url_key or 'label' not in columns:
                db.execute('INSERT INTO excluded_files VALUES (?,?)', (path.relative_to(ROOT).as_posix(), 'No URL and label columns. Engineered features cannot reconstruct original URLs.'))
                continue
            phi = path.parent.name == 'raw'
            def records():
                for line, row in enumerate(reader, 2):
                    label = row[columns['label']].strip()
                    name = row.get('source', '')
                    cls = ({'0': 'phishing', '1': 'legitimate'} if phi else {'0': 'legitimate', '1': 'phishing'}).get(label)
                    if 'tranco' in name.lower():
                        cls = 'benign_proxy'
                    yield line, row[url_key], label, cls, name, row.get('label_semantics', 'SOURCE_PROVIDED_LABEL'), row.get('source_role', '')
            role = 'EXTERNAL_EVALUATION' if 'external' in path.parts else ('RAW_SOURCE' if phi else 'VERSIONED_DEVELOPMENT_SPLIT')
            ingest(path, records(), '0=phishing;1=legitimate' if phi else '0=legitimate;1=phishing;Tranco=benign_proxy', role,
                   'PhiUSIIL' if phi else ('CommonCrawl' if 'commoncrawl_benign' in path.parts else 'PhiUSIIL_processed'),
                   None if role != 'VERSIONED_DEVELOPMENT_SPLIT' else path.parent.name + '/' + path.stem)

    path = ROOT / 'data/external/phishtank/online-valid.csv.gz'
    with gzip.open(path, 'rt', encoding='utf-8-sig', newline='') as handle:
        rows = ((i, r['url'], r['verified'], 'phishing' if r['verified'].lower() == 'yes' else None,
                 'PhishTank', 'PUBLISHER_VERIFIED_AT_COLLECTION', 'RAW_PHISHING_SOURCE') for i, r in enumerate(csv.DictReader(handle), 2))
        ingest(path, rows, 'Publisher verified=yes -> phishing at collection time', 'RAW_PHISHING_SOURCE', 'PhishTank')
    path = ROOT / 'data/external/tranco/top-1m.csv.zip'
    with zipfile.ZipFile(path) as archive, archive.open('top-1m.csv') as raw, io.TextIOWrapper(raw, encoding='utf-8-sig', newline='') as handle:
        rows = ((i, 'https://' + row[1].strip(), row[0], 'benign_proxy', 'Tranco', 'POPULARITY_PROXY_ONLY', 'RAW_POPULARITY_PROXY') for i, row in enumerate(csv.reader(handle), 1) if len(row) >= 2)
        ingest(path, rows, 'Domain rank -> benign_proxy, not verified legitimate', 'RAW_POPULARITY_PROXY', 'Tranco')
    path = ROOT / 'data/external/v4_fresh/openphish_community_feed.txt'
    with path.open(encoding='utf-8-sig') as handle:
        rows = ((i, line.strip(), 'publisher_phishing_feed', 'phishing', 'OpenPhish', 'PUBLISHER_FEED_AT_COLLECTION', 'EXTERNAL_EVALUATION') for i, line in enumerate(handle, 1) if line.strip())
        ingest(path, rows, 'Publisher phishing feed membership', 'EXTERNAL_EVALUATION', 'OpenPhish')

    db.executescript('''
    CREATE INDEX observations_url_label ON observations(url_id,classification);
    CREATE INDEX observations_source ON observations(source_file_id);
    CREATE INDEX urls_hostname ON urls(hostname);
    CREATE VIEW url_labels AS
      SELECT u.id,u.canonical_url,u.hostname,COUNT(o.id) AS observation_count,
        CASE WHEN MAX(o.classification='phishing') AND MAX(o.classification='legitimate') THEN 'conflict'
             WHEN MAX(o.classification='phishing') THEN 'phishing'
             WHEN MAX(o.classification='legitimate') THEN 'legitimate' ELSE 'benign_proxy' END AS classification,
        MAX(o.classification='benign_proxy') AS has_proxy_observation
      FROM urls u JOIN observations o ON u.id=o.url_id GROUP BY u.id;
    CREATE VIEW phishing_urls AS SELECT * FROM url_labels WHERE classification='phishing';
    CREATE VIEW legitimate_urls AS SELECT * FROM url_labels WHERE classification='legitimate';
    CREATE VIEW benign_proxy_urls AS SELECT * FROM url_labels WHERE classification='benign_proxy';
    CREATE VIEW conflicting_urls AS SELECT * FROM url_labels WHERE classification='conflict';
    ''')
    assert db.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    summary = {'unique_urls': db.execute('SELECT count(*) FROM urls').fetchone()[0],
               'observations': db.execute('SELECT count(*) FROM observations').fetchone()[0],
               'class_counts': dict(db.execute('SELECT classification,count(*) FROM url_labels GROUP BY classification')),
               'sources': [dict(zip(['path','imported','rejected'], r)) for r in db.execute('SELECT path,imported_rows,rejected_rows FROM source_files')],
               'excluded': [dict(zip(['path','reason'], r)) for r in db.execute('SELECT * FROM excluded_files')],
               'integrity_check': 'ok', 'foreign_key_check': 'passed'}
    db.commit()
    db.close()
    staging.rename(TARGET)
    (OUTPUT / 'import_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('sources','excluded')}, indent=2))

if __name__ == '__main__':
    main()
