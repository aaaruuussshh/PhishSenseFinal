"""Frozen V4 benign-only Common Crawl external benchmark; offline inference."""
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import urlsplit
import joblib
import numpy as np
from . import pipeline_v4 as v
from . import validate_v4_fresh as fresh

ROOT=v.ROOT;REPORT=v.REPORT;DIR=ROOT/'data/external/commoncrawl_benign'


def main():
    files=sorted(p for p in DIR.rglob('*') if p.is_file())
    assert len(files)==1 and files[0].name=='dataset2.csv','Inspect changed source inventory before continuing'
    path=files[0];source_sha=v.sha(path)
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f);columns=reader.fieldnames
        assert columns==['URL','Label']
        counts=Counter();raw=[];total=0
        for row in reader:
            assert None not in row and row['URL'] is not None and row['Label'] is not None
            total+=1;counts[row['Label']]+=1
            # Phishing URLs never enter normalization/features/diagnostics/inference.
            if row['Label']=='0':raw.append(row['URL'])
    assert dict(counts)=={'1':54807,'0':94919} and total==149726,'Mapping needs manual review if actual distribution differs'
    provenance={'dataset_title':'Phishing URL dataset','contributor':'Tandin Wangchuk',
        'doi':'10.17632/3jddhy2f6s.1','official_record':'https://data.mendeley.com/datasets/3jddhy2f6s/1',
        'role':'FRESH_EXTERNAL_BENIGN_COMMONCRAWL','legitimate_source':'Common Crawl CC-MAIN-2024-33',
        'filename':str(path.relative_to(ROOT)),'sha256':source_sha,'file_size':path.stat().st_size,
        'raw_columns':columns,'raw_total_rows':total,'url_column':'URL','label_column':'Label','label_values':dict(counts),
        'legitimate_label_used':'0','label_semantics_evidence':'Unique exact match between original record class census (94,919 legitimate / 54,807 phishing) and local label census (0=94,919 / 1=54,807). Mapping is dataset-specific, not assumed from numeric encoding.',
        'download_timestamp':'Not supplied; filesystem timestamp is not asserted as download time.',
        'inspection_utc':datetime.now(timezone.utc).isoformat(),'phishing_subset_used':False,'dataset_engineered_features_used':False}
    # Preserve all frozen artifacts and downloaded OpenPhish results before new inference.
    fresh.preservation()
    saved=json.loads((REPORT/'v4_fresh_external_metrics.json').read_text())
    assert saved['openphish']['routing']['escalation_rate']==0.9789029535864979
    snapshots={str(p.relative_to(ROOT)):v.sha(p) for p in [path,
        fresh.OUT/'global_development_registered_domains.txt',fresh.OUT/'openphish_scores.csv',
        ROOT/'artifacts/phishsense_url_v4.joblib',ROOT/'artifacts/feature_schema_v4.json',
        ROOT/'artifacts/model_metadata_v4.json',REPORT/'v4_frozen_configuration.json']}
    policy={'declared_utc':datetime.now(timezone.utc).isoformat(),'threshold_medium':.1629,'threshold_high':.6888,
        'benign_escalation_max':.10,'strong_benign_max':.05,'high_concern_above':.01,
        'minimum_retained_rows':5000,'minimum_domains':1000,'model_training':False,
        'shift_rule':json.loads(fresh.POL.read_text())['source_shift_rule'],
        'legitimate_label':'0','phishing_rows':'Only class census inspection; raw phishing URLs excluded from all evaluation/diagnostics.',
        'source_provenance':provenance,'before_hashes':snapshots}
    target=REPORT/'v4_commoncrawl_external_policy.json'
    assert not target.exists(),'Do not silently repeat the external evaluation'
    fresh.dump(target,policy)
    domain_path=fresh.OUT/'global_development_registered_domains.txt'
    assert v.sha(domain_path)==saved['development']['domain_set_sha256']
    domains=set(domain_path.read_text(encoding='utf-8').splitlines())
    assert len(domains)==saved['development']['domain_count']
    with (fresh.OUT/'openphish_scores.csv').open(encoding='utf-8',newline='') as f:op=list(csv.DictReader(f))
    opdomains={row['registered_domain'] for row in op};po=np.asarray([float(row['probability']) for row in op])
    bundle=joblib.load(ROOT/'artifacts/phishsense_url_v4.joblib');fresh.BUNDLE=bundle
    config=json.loads((REPORT/'v4_frozen_configuration.json').read_text())
    assert config['C']==1 and config['calibration'] is None and config['feature_count']==30
    assert config['threshold_medium']==.1629 and config['threshold_high']==.6888
    assert bundle['calibration'] is None and len(bundle['retained_v3_indices'])==30
    # Canonical overlap is necessarily excluded by its registered domain. The
    # already frozen domain union is reused; prior reference is not re-scored.
    rows,census=fresh.clean(raw,domains,set(),opdomains)
    census.pop('exact_canonical_development_overlap')
    census.pop('remaining_exact_canonical_development_overlap')
    census['exact_canonical_overlap_policy']='Necessarily excluded by registered-domain overlap; no redundant pre-exclusion count computed in this continuation.'
    assert rows,'No retained legitimate rows available'
    x,p=fresh.score(rows,bundle);fresh.save_scores('commoncrawl_benign',rows,p)
    masks={'HAS_PATH':[],'HAS_QUERY':[],'HAS_PATH_AND_QUERY':[],'ROOT_LIKE':[]}
    for row in rows:
        u=urlsplit(row['canonical_url']);a=bool(u.path);b=bool(u.query)
        for key,value in [('HAS_PATH',a),('HAS_QUERY',b),('HAS_PATH_AND_QUERY',a and b),('ROOT_LIKE',not a and not b)]:masks[key].append(value)
    groups={key:fresh.routing(p[np.asarray(mask,dtype=bool)]) for key,mask in masks.items()}
    va=v.load_rows('validation.csv');xv,yv,mv=v.arrays(va)
    pv=bundle['model'].predict_proba(xv[:,bundle['retained_v3_indices']])[:,1]
    shifts={'commoncrawl_vs_phiusiil_benign_validation':fresh.shift(p,pv[mv[:,1]]),
            'commoncrawl_vs_tranco_proxy_validation':fresh.shift(p,pv[mv[:,3]])}
    fixtures=v.fixture_arrays(v.load_rows('train.csv'))
    inv=v.invariance(bundle['model'],bundle['retained_v3_indices'],fixtures,t=.1629,h=.6888)
    zero=not ({row['registered_domain'] for row in rows}&domains)
    cross=not ({row['registered_domain'] for row in rows}&opdomains)
    benign_gate=bool(np.sum(p>=.1629)*10<=len(p))
    open_gate=bool(np.sum(po>=.1629)*100>=95*len(po))
    passed=benign_gate and open_gate and zero and cross and inv['pass']
    error_analysis=fresh.errors(x,p,False)
    error_analysis.update(group_a='Common Crawl benign MEDIUM/HIGH',group_b='Common Crawl benign LOW')
    result={'provenance':provenance,'census':census,'sample_limited':len(rows)<5000 or census['unique_registered_domains']<1000,
        'routing':fresh.routing(p),'subgroups':groups,'error_analysis':error_analysis,
        'source_shift':shifts,'invariance':inv,'gates':{'benign':benign_gate,'openphish':open_gate,
            'zero_development_domain_overlap':zero,'zero_openphish_domain_overlap':cross,'invariance':inv['pass']},
        'strong_5_percent_target':bool(np.sum(p>=.1629)*20<=len(p)),
        'high_false_alert_concern':bool(np.sum(p>=.6888)*100>len(p)),
        'balanced_external_high_precision_diagnostic':float(np.mean(po>=.6888)/(np.mean(po>=.6888)+np.mean(p>=.6888))),
        'fresh_external_validation':'PASS_WITH_OPENPHISH_SAMPLE_LIMITATION' if passed else 'FAIL',
        'onnx':{'export':False,'path':None,'maximum_probability_delta':None,'routing_disagreements':None},
        'frozen_artifacts_unchanged':fresh.preservation(),
        'after_hashes':{name:v.sha(ROOT/name) for name in snapshots}}
    assert result['after_hashes']==snapshots
    fresh.dump(REPORT/'v4_commoncrawl_external_metrics.json',result)
    saved.update(commoncrawl_benign=result,fresh_external_validation=result['fresh_external_validation'],
        balanced_external_high_precision_diagnostic=result['balanced_external_high_precision_diagnostic'],
        strong_5_percent_benign_target=result['strong_5_percent_target'],high_false_alert_concern=result['high_false_alert_concern'],
        blockers=[] if passed else ['Frozen V4 failed the fresh Common Crawl benign escalation gate. No repair or tuning performed.'],
        frozen_artifacts_unchanged=True)
    saved['gates']['commoncrawl_benign']=benign_gate
    saved['source_shift'].update(shifts)
    fresh.dump(REPORT/'v4_fresh_external_metrics.json',saved)
    report='# V4 fresh Common Crawl legitimate benchmark\n\n**'+result['fresh_external_validation']+'**. V4 and Android remain HOLD pending the final decision.\n\n'
    report+='Source: [original Mendeley record](https://data.mendeley.com/datasets/3jddhy2f6s/1), DOI `10.17632/3jddhy2f6s.1`, Tandin Wangchuk. This historical Common Crawl-derived subset is development-unseen after registered-domain exclusion, not evidence of current URL liveness or absolute safety. No URL was browsed or resolved. Only dataset URL strings and legitimate identities were used. Numeric mapping was verified against the original record census, not assumed.\n\n'
    report+='All files in the supplied directory were inspected: only dataset2.csv exists, with URL and Label columns and no engineered feature columns. The original dataset file is untouched. Phishing rows were used only to identify label counts; their raw URLs never entered inference or diagnostics.\n\n'
    report+='The prior frozen global domain union (308,679 domains across all V1/V2/V3 splits; V4 reused V3) was verified by SHA and reused. Every retained URL has zero prior-development and cleaned OpenPhish domain overlap. Paths and queries remain intact under frozen V4 normalization.\n\n'
    report+='## Complete results\n'+v.jsonblock(result)
    report+='\nSubgroup HAS_PATH and HAS_QUERY masks overlap; HAS_PATH_AND_QUERY is their intersection. ROOT_LIKE has neither meaningful path nor query after frozen normalization.\n'
    report+='\nError comparisons use escalated benign vs LOW benign. All 30 frozen features are aggregated; no feature inference or repair from differences. Source shift uses the previously declared KS/routing-difference diagnostic cutoffs; comparisons use only frozen V4 VALIDATION predictions. The internal reference set was not re-evaluated.\n'
    report+='\nBalanced HIGH precision assumes equal class weights: OpenPhish HIGH rate / (OpenPhish HIGH rate + Common Crawl benign HIGH rate). It is descriptive, not an operational prevalence-independent precision estimate. OpenPhish remains SAMPLE_LIMITED; observations are clustered by domain. No retraining or threshold/C/calibration/weight/token/feature changes.\n'
    (REPORT/'V4_COMMONCRAWL_EXTERNAL_VALIDATION.md').write_text(report,encoding='utf-8')
    with (REPORT/'V4_FRESH_EXTERNAL_VALIDATION.md').open('a',encoding='utf-8') as f:
        f.write('\n## Common Crawl replacement benign benchmark\n\nThe ISCX All.csv rejection remains recorded. Common Crawl legitimate URLs replace that unavailable raw-URL benchmark for the requested fresh benign gate. The current combined result is **'+result['fresh_external_validation']+'**; earlier INCOMPLETE status is historical. Full provenance/census/subgroups/errors/shift and unchanged-artifact hashes are in `V4_COMMONCRAWL_EXTERNAL_VALIDATION.md` and `v4_commoncrawl_external_metrics.json`.\n'+v.jsonblock({key:result[key] for key in ['provenance','census','routing','subgroups','gates','invariance','fresh_external_validation','onnx']}))
    print(json.dumps({key:result[key] for key in ['census','routing','subgroups','sample_limited','strong_5_percent_target','high_false_alert_concern','balanced_external_high_precision_diagnostic','gates','fresh_external_validation']},indent=2))
    if passed:print('ONNX_EXPORT_REQUIRED_NEXT: fresh gates passed; complete conditional parity before final response.',flush=True)


if __name__=='__main__':main()
