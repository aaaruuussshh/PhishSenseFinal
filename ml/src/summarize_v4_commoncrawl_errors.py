"""Aggregate frozen features for saved benign results; no model inference."""
import csv
import json
import numpy as np
from . import pipeline_v4 as v
from . import validate_v4_fresh as fresh


def main():
    path=v.REPORT/'v4_commoncrawl_external_metrics.json'
    r=json.loads(path.read_text())
    config=json.loads((v.REPORT/'v4_frozen_configuration.json').read_text())
    with (fresh.OUT/'commoncrawl_benign_scores.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    assert all(row['band'] in {'MEDIUM','HIGH'} for row in rows)
    x=np.asarray([v.extract_features(row['canonical_url']) for row in rows],dtype=np.float32)[:,config['retained_v3_indices']]
    aggregate=[]
    for j,index in enumerate(config['retained_v3_indices']):
        z=x[:,j].astype(float)
        aggregate.append({'feature':v.NAMES[index],'count':len(z),'mean':float(z.mean()),
            'min':float(z.min()),'p10':float(np.percentile(z,10)),'median':float(np.median(z)),
            'p90':float(np.percentile(z,90)),'max':float(z.max())})
    r['error_analysis'].update(group_a='Common Crawl benign MEDIUM/HIGH',group_b='Common Crawl benign LOW',
        comparison_unavailable=True,reason='There are zero retained benign LOW URLs. Within-source escalated-vs-LOW feature differences cannot be estimated.',
        escalated_feature_aggregates=aggregate)
    r['final_verdict']='V4_FRESH_EXTERNAL_FAIL_ANDROID_HOLD'
    r['frozen_artifacts_unchanged']=fresh.preservation()
    fresh.dump(path,r)
    saved=json.loads((v.REPORT/'v4_fresh_external_metrics.json').read_text());saved['commoncrawl_benign']=r
    saved['invariance']=r['invariance'];saved['final_verdict']=r['final_verdict']
    fresh.dump(v.REPORT/'v4_fresh_external_metrics.json',saved)
    text='\n## Final decision and benign error aggregates\n\n**V4_FRESH_EXTERNAL_FAIL_ANDROID_HOLD**. The frozen 10% benign escalation gate failed: 100% of retained legitimate URLs escalated, and 99.9104% entered HIGH. ONNX export is prohibited by the failed gate. No model or threshold repair was attempted.\n\nNo benign LOW URLs remain, so escalated-vs-LOW feature differences are not estimable. The following existing-feature aggregates describe the errors without fabricating a comparison. Domains are clustered and the benchmark is SAMPLE_LIMITED (4,464 rows, 405 domains).\n'+v.jsonblock(aggregate)
    for name in ['V4_COMMONCRAWL_EXTERNAL_VALIDATION.md','V4_FRESH_EXTERNAL_VALIDATION.md']:
        with (v.REPORT/name).open('a',encoding='utf-8') as f:f.write(text)
    print(json.dumps(aggregate,indent=2))


if __name__=='__main__':main()
