"""Inspect the supplied official table without using precomputed features."""
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'data/external/iscx_url2016/All.csv'
REPORT=ROOT/'reports'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    before=sha(SOURCE)
    with SOURCE.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f);columns=reader.fieldnames
        assert columns and len(columns)==len(set(columns))
        text_counts={name:Counter() for name in columns}
        counts=Counter();total=0;malformed=0
        for row in reader:
            total+=1
            if None in row or any(row[n] is None for n in columns):malformed+=1;continue
            counts[row['URL_Type_obf_Type']]+=1
            for name in columns:
                value=row[name]
                try:float(value)
                except ValueError:text_counts[name][value]+=1
    nonnumeric={n:{'count':sum(c.values()),'unique_count':len(c),'values':dict(c) if len(c)<=20 else 'OMITTED'} for n,c in text_counts.items() if c}
    raw_url_columns=[n for n,c in text_counts.items() if any(value.strip().lower().startswith(('http://','https://','www.','//')) for value in c)]
    assert not raw_url_columns,'Raw URL evidence found: inspect before deciding'
    result={'inspection_utc':datetime.now(timezone.utc).isoformat(),'file':str(SOURCE.resolve()),
        'provenance':'User confirms official UNB/CIC file downloaded directly after registration.',
        'sha256':before,'columns':columns,'column_count':len(columns),'total_rows':total,
        'malformed_rows':malformed,'label_column':'URL_Type_obf_Type','label_counts':dict(counts),
        'benign_label_present':[x for x in counts if x.strip().lower() in {'benign','legitimate'}],
        'raw_url_column':None,'nonnumeric_columns':nonnumeric,
        'verdict':'CANNOT_SUPPORT_REQUIRED_EXTERNAL_BENIGN_TEST',
        'reason':'All.csv contains precomputed feature columns and class labels, but no raw URL strings. Original URLs, paths, queries and registered domains cannot be recovered reliably from these features.',
        'inference_run':False,'benign_labels_only_census':sum(n for k,n in counts.items() if k.strip().lower() in {'benign','legitimate'}),
        'precomputed_features_used_for_inference':False,'source_unchanged':sha(SOURCE)==before}
    manifest=json.loads((REPORT/'v4_fresh_preservation_manifest.json').read_text())
    result['frozen_artifacts_unchanged']=all(sha(ROOT/name)==digest for name,digest in manifest['before'].items())
    assert result['source_unchanged'] and result['frozen_artifacts_unchanged']
    (REPORT/'v4_iscx_all_schema_inspection.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    metrics_path=REPORT/'v4_fresh_external_metrics.json'
    metrics=json.loads(metrics_path.read_text());metrics['iscx_file_inspection']=result
    metrics['blockers']=[result['reason'],'OpenPhish evaluation is SAMPLE_LIMITED (237 URLs, 208 domains).']
    metrics['fresh_external_validation']='INCOMPLETE'
    metrics_path.write_text(json.dumps(metrics,indent=2)+'\n',encoding='utf-8')
    with (REPORT/'V4_FRESH_EXTERNAL_VALIDATION.md').open('a',encoding='utf-8') as f:
        f.write('\n## Official All.csv inspection — continuation\n\nThe user supplied `ml/data/external/iscx_url2016/All.csv` after official registration. This resolves the earlier download-access blocker. It does **not** supply the raw URL strings required for the benign deep-link evaluation. The complete schema contains '+str(len(columns))+' precomputed feature/class columns; every non-label cell is numeric or a numeric missing-value representation. `URL_Type_obf_Type` supplies reliable class identities, including the exact benign identity recorded below. No raw URL column exists.\n\n')
        f.write('SHA-256: `'+before+'`. File bytes and all frozen V4 artifacts remained unchanged. No feature values were used for inference, no non-benign rows were evaluated, and no URL reconstruction was attempted. ISCX inference, deduplication, domain exclusions and subgroup routing were **not run**. Overall fresh validation remains **INCOMPLETE/HOLD**; ONNX was not exported. Obtain the official original benign URL list with preserved paths and queries to continue.\n\n```json\n'+json.dumps(result,indent=2)+'\n```\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
