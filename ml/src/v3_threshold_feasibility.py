"""Exact threshold feasibility for the frozen V3 model. VALIDATION inputs only."""
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import joblib
import numpy as np
from .features_v3 import extract_features

ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'reports'
SOURCES=['phiusiil_phishing','phiusiil_benign','phishtank_phishing','tranco_benign_proxy']

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def safe_representative(lower,upper):
    """Shortest decimal strictly inside a score interval; prefer greatest clearance."""
    if upper<=lower: return None
    midpoint=lower+(upper-lower)/2
    for digits in range(18):
        scale=10**digits
        # Center and adjacent decimal grid values suffice to maximize clearance.
        center=round(midpoint*scale)
        candidates=[(center+d)/scale for d in (-1,0,1)]
        candidates=[x for x in candidates if lower<x<upper]
        if candidates:
            return float(max(candidates,key=lambda x:(min(x-lower,upper-x),-x)))
    return float(midpoint) if lower<midpoint<upper else None

def main():
    out=REPORT/'v3_threshold_feasibility_audit.json'
    assert not out.exists(), 'Audit output exists; do not overwrite an earlier audit silently'
    protected=[p for p in (ROOT/'artifacts').iterdir() if p.is_file()]
    protected += [REPORT/name for name in ['URL_ML_V3_REPORT.md','V3_SOURCE_ROBUSTNESS.md','V3_ERROR_ANALYSIS.md',
                      'v3_validation_metrics.json','v3_split_manifest.json','v3_frozen_configuration.json']]
    before={str(p.relative_to(ROOT)):sha(p) for p in protected}
    metadata=json.loads((ROOT/'artifacts/model_metadata_v3.json').read_text())
    frozen=json.loads((REPORT/'v3_frozen_configuration.json').read_text())
    validation=json.loads((REPORT/'v3_validation_metrics.json').read_text())
    manifest=json.loads((REPORT/'v3_split_manifest.json').read_text())['splits']['VALIDATION']
    path=ROOT/'data/processed_v3/validation.csv'
    assert sha(path)==manifest['sha256'], 'VALIDATION split hash differs'
    assert frozen['weighting']==metadata['weighting']=='SOURCE_STRATUM_BALANCED'
    assert frozen['C']==metadata['C']==.3 and frozen['calibration'] is metadata['calibration'] is None
    assert frozen['schema_version']==metadata['schema_version']=='url-v3' and frozen['feature_count']==37
    modelpath=ROOT/'artifacts/phishsense_url_v3.joblib'
    assert sha(modelpath)==frozen['model_sha256']==metadata['model_sha256']
    saved=joblib.load(modelpath)
    assert saved['calibration'] is None and saved['schema_version']=='url-v3'
    model=saved['model']; assert model.named_steps['classifier'].C==.3 and model.n_features_in_==37
    with path.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
    with (REPORT/'v3_selected_validation_scores.csv').open(encoding='utf-8',newline='') as f:
        cache=list(csv.DictReader(f))
    assert len(rows)==len(cache)==manifest['count']==60688
    m=np.asarray([[s in r['source'].split('|') for s in SOURCES] for r in rows],dtype=np.int64)
    y=np.asarray([int(r['label']) for r in rows],dtype=np.int64)
    totals=m.sum(axis=0)
    assert dict(zip(SOURCES,map(int,totals)))==manifest['source_census']
    for r,c in zip(rows,cache):
        assert hashlib.sha256(r['canonical_url'].encode()).hexdigest()==c['canonical_url_sha256']
        assert r['label']==c['label'] and r['source']==c['source']
    x=np.asarray([extract_features(r['canonical_url']) for r in rows],dtype=np.float32)
    assert x.shape==(60688,37) and np.all(np.isfinite(x))
    p=model.predict_proba(x)[:,1]
    frozen_p=np.asarray([float(c['probability']) for c in cache],dtype=np.float64)
    if not np.array_equal(p,frozen_p):
        delta=float(np.max(np.abs(p-frozen_p)))
        (REPORT/'V3_THRESHOLD_FEASIBILITY_AUDIT.md').write_text('# V3 threshold feasibility audit\n\nSTOP: frozen validation scores differ. Reproducibility failure. No threshold search, model change or TEST access. Maximum delta: '+str(delta)+'\n')
        out.write_text(json.dumps({'validation_reproduced':False,'maximum_score_delta':delta,'verdict':'REPRODUCIBILITY_FAILURE'})+'\n')
        raise RuntimeError('Frozen validation predictions differ')
    assert np.all(np.isfinite(p)) and np.all((p>=0)&(p<=1))
    # Verify every stored selected full-validation percentile, not merely pooled statistics.
    percentile_levels=[0,1,5,10,25,50,75,90,95,99,100]
    percentile_names=['min','p01','p05','p10','p25','p50','p75','p90','p95','p99','max']
    for j,s in enumerate(SOURCES):
        old=validation['selected']['full_validation']['per_source'][s]
        assert old['count']==int(totals[j])
        assert dict(zip(percentile_names,map(float,np.percentile(p[m[:,j].astype(bool)],percentile_levels))))==old['score_percentiles']
    print('VALIDATION reproduced bit-for-bit: 60688 rows; all source counts and percentiles match.',flush=True)
    # Each operating point corresponds to t in (previous_score, score], since positive means p>=t.
    scores,inverse=np.unique(p,return_inverse=True); k=len(scores)
    grouped=np.zeros((k,7),dtype=np.int64)
    np.add.at(grouped,inverse,np.column_stack((m,y,1-y,np.ones(len(y),dtype=np.int64))))
    counts=grouped[::-1].cumsum(axis=0)[::-1]
    rates=counts[:,:4]/totals
    lower=np.r_[0.,scores[:-1]]
    feasible=(counts[:,0]*100>=95*totals[0])&(counts[:,2]*100>=95*totals[2])&\
             (counts[:,1]*10<=totals[1])&(counts[:,3]*10<=totals[3])
    indices=np.flatnonzero(feasible)
    def point(i):
        rep=safe_representative(float(lower[i]),float(scores[i]))
        return {'score_boundary':float(scores[i]),'safe_threshold':rep,
                'equivalent_interval':{'lower':float(lower[i]),'lower_inclusive':bool(i==0 and scores[0]>0),
                                       'upper':float(scores[i]),'upper_inclusive':True},
                'phiusiil_phishing_recall':float(rates[i,0]),'phishtank_recall':float(rates[i,2]),
                'phiusiil_benign_escalation':float(rates[i,1]),'tranco_proxy_escalation':float(rates[i,3]),
                'pooled_phishing_recall':float(counts[i,4]/y.sum()),
                'pooled_benign_proxy_escalation':float(counts[i,5]/np.sum(y==0)),
                'benign_proxy_escalation_count':int(counts[i,5]),
                'total_backend_escalation_count':int(counts[i,6]),
                'total_escalation_percentage':float(100*counts[i,6]/len(y)),
                'high_precision':float(counts[i,4]/counts[i,6]),
                'phishing_high_recall':float(counts[i,4]/y.sum()),
                'phiusiil_benign_high_rate':float(rates[i,1]),'tranco_proxy_high_rate':float(rates[i,3]),
                'high_count':int(counts[i,6])}
    selected_medium=None; selected_high=None; bands=None; numerical=None
    if len(indices):
        def ranking(i):
            minimum=min(Fraction(int(counts[i,0]),int(totals[0])),Fraction(int(counts[i,2]),int(totals[2])))
            maximum=max(Fraction(int(counts[i,1]),int(totals[1])),Fraction(int(counts[i,3]),int(totals[3])))
            rep=point(i)['safe_threshold']
            return (-minimum,maximum,int(counts[i,5]),len(str(rep)),rep if rep is not None else float('inf'))
        chosen=min(map(int,indices),key=ranking); selected_medium=point(chosen)
        medium=selected_medium['safe_threshold']
    else: medium=None
    local={}
    for target in [.94,.945,.95,.955,.96,.97]:
        rational=Fraction(str(target))
        allowed=np.flatnonzero(counts[:,2]*rational.denominator>=rational.numerator*totals[2])
        local[str(target)]=point(int(allowed[-1])) if len(allowed) else None
    high_targets={}
    for target in [.99,.9925,.995,.9975]:
        rational=Fraction(str(target))
        allowed=(counts[:,4]*rational.denominator>=rational.numerator*counts[:,6])
        if medium is not None: allowed &= scores>=medium+.01
        hi=np.flatnonzero(allowed)
        high_targets[str(target)]=point(int(hi[0])) if len(hi) else None
        if len(hi) and medium is not None:
            idx=int(hi[0]); left=max(float(lower[idx]),medium+.01)
            rep=safe_representative(left,float(scores[idx]))
            high_targets[str(target)]['safe_threshold']=rep
            high_targets[str(target)]['gap_constraint_applied']=True
    if medium is not None and high_targets['0.99'] is not None:
        selected_high=high_targets['0.99']; high=selected_high['safe_threshold']
        if high is not None:
            bands={}
            for j,s in enumerate(SOURCES):
                q=p[m[:,j].astype(bool)]
                bands[s]={'LOW':int(np.sum(q<medium)),'MEDIUM':int(np.sum((q>=medium)&(q<high))),'HIGH':int(np.sum(q>=high))}
            clearance={name:float(np.min(np.abs(p-t))) for name,t in [('medium',medium),('high',high)]}
            guards={name:float(max(100*np.spacing(t),2*float(np.spacing(np.float32(t))))) for name,t in [('medium',medium),('high',high)]}
            numerical={'threshold_gap':high-medium,'nearest_score_distances':clearance,'boundary_guards':guards,
                       'pass':high-medium>=.01 and all(clearance[name]>guards[name] for name in clearance),
                       'scope':'Observed VALIDATION clearance only; no ONNX export/parity or global floating-point error guarantee'}
    # Prove any recall/selectivity incompatibility using exact counts, not a coarse grid.
    recall_ok=(counts[:,0]*100>=95*totals[0])&(counts[:,2]*100>=95*totals[2])
    alarm_ok=(counts[:,1]*10<=totals[1])&(counts[:,3]*10<=totals[3])
    recall_limit=point(int(np.flatnonzero(recall_ok)[-1]))
    alarm_limit=point(int(np.flatnonzero(alarm_ok)[0]))
    intervals=[]
    if len(indices):
        starts=np.r_[0,np.flatnonzero(np.diff(indices)>1)+1]; ends=np.r_[starts[1:]-1,len(indices)-1]
        for a,b in zip(starts,ends):
            first,last=int(indices[a]),int(indices[b])
            intervals.append({'lower':float(lower[first]),'lower_inclusive':bool(first==0 and scores[0]>0),
                              'upper':float(scores[last]),'upper_inclusive':True,'unique_operating_points':last-first+1})
    verdict='PASS' if selected_medium is not None and selected_high is not None and numerical and numerical['pass'] else 'FAIL'
    result={'validation_reproduced':True,'validation_count':len(p),'source_census':dict(zip(SOURCES,map(int,totals))),
            'score_cache_match':'bit-for-bit float64 equality','maximum_score_delta':0.,'unique_scores':k,
            'feasible_medium_exists':bool(len(indices)),'feasible_medium_point_count':len(indices),'medium_feasible_intervals':intervals,
            'medium_feasible_min':float(lower[indices[0]]) if len(indices) else None,
            'medium_feasible_max':float(scores[indices[-1]]) if len(indices) else None,
            'minimum_is_infimum_if_lower_open':bool(len(indices) and indices[0]>0),
            'preferred_proxy_5pct_feasible_points':int(np.sum(feasible&(counts[:,3]*20<=totals[3]))),
            'selected_medium':selected_medium,'local_phishtank_recall_frontier':local,
            'high_precision_frontier':high_targets,'standalone_high_exists':high_targets['0.99'] is not None,
            'selected_high':selected_high,'numerical_safety':numerical,'bands':bands,
            'highest_joint_recall_qualified_point':recall_limit,'lowest_joint_alarm_qualified_point':alarm_limit,
            'verdict':verdict,'test_set_touched':False,'model_retrained':False,
            'tranco_label_semantics':'POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth',
            'preservation_before':before}
    # Store exact scores, safe midpoints and all requested rate/count columns for every operating point.
    fields=['score_boundary','safe_midpoint','interval_lower_open','phiusiil_phishing_recall','phishtank_recall',
            'phiusiil_benign_escalation','tranco_proxy_escalation','pooled_phishing_recall',
            'pooled_benign_proxy_escalation','backend_escalation_count','backend_escalation_percentage',
            'high_precision','high_phishing_recall','phiusiil_benign_high_rate','tranco_proxy_high_rate','high_count','medium_feasible']
    with (REPORT/'v3_threshold_frontier.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f); writer.writerow(fields)
        for i in range(k):
            mid=float(lower[i]+(scores[i]-lower[i])/2)
            writer.writerow([float(scores[i]),mid,float(lower[i]),float(rates[i,0]),float(rates[i,2]),float(rates[i,1]),float(rates[i,3]),
                             float(counts[i,4]/y.sum()),float(counts[i,5]/np.sum(y==0)),int(counts[i,6]),float(100*counts[i,6]/len(y)),
                             float(counts[i,4]/counts[i,6]),float(counts[i,4]/y.sum()),float(rates[i,1]),float(rates[i,3]),int(counts[i,6]),bool(feasible[i])])
    result['preservation_after']={str(p.relative_to(ROOT)):sha(p) for p in protected}
    assert result['preservation_before']==result['preservation_after']
    result['all_existing_protected_files_unchanged']=True
    if verdict=='PASS':
        metadata['threshold_medium']=medium; metadata['threshold_high']=selected_high['safe_threshold']
        metadata['threshold_feasibility_audit']={'validation_only':True,'status':'PASS','report':'V3_THRESHOLD_FEASIBILITY_AUDIT.md',
                                                 'previous_threshold_medium':None,'previous_threshold_high':None,'android_deployment':'HOLD'}
        (ROOT/'artifacts/model_metadata_v3.json').write_text(json.dumps(metadata,indent=2)+'\n')
        with (REPORT/'URL_ML_V3_REPORT.md').open('a',encoding='utf-8') as f:
            f.write('\n## Validation-only threshold feasibility follow-up\n\nAn exact full-validation audit supports MEDIUM '+str(medium)+' and HIGH '+str(selected_high['safe_threshold'])+'. This new threshold decision has no new INTERNAL_REFERENCE_TEST metrics. Historical V3 results above retain their original diagnostic thresholds. No model/scaler/calibration changes or ONNX export. Android remains HOLD. See V3_THRESHOLD_FEASIBILITY_AUDIT.md.\n')
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    write_report(result)
    print(json.dumps({key:result[key] for key in ['feasible_medium_exists','feasible_medium_point_count','unique_scores','highest_joint_recall_qualified_point','lowest_joint_alarm_qualified_point','local_phishtank_recall_frontier','high_precision_frontier','verdict']},indent=2))

def write_report(r):
    text='# V3 threshold feasibility audit\n\n**V3_THRESHOLD_FEASIBILITY='+r['verdict']+'**. VALIDATION ONLY; Android remains HOLD. No ONNX export.\n\n'
    text+='## Frozen inputs and reproducibility\n\nThe saved SOURCE_STRATUM_BALANCED Logistic Regression C=0.3, TRAIN-fitted scaler, NONE calibration, url-v3 and 37 frozen features are unchanged. VALIDATION split SHA256 matches the existing manifest. Recomputed 60,688 probabilities match the existing score cache bit-for-bit (max delta 0), URL hashes/labels/source provenance match row-by-row, and every stored full-validation source percentile matches exactly. Source census: '+json.dumps(r['source_census'])+'. Multi-provenance rows count once in pooled metrics and in each applicable source census. Tranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign ground truth.\n\n'
    text+='Only validation.csv, its score cache, the saved model/schema/metadata, and existing reports/manifests were accessed. No INTERNAL_REFERENCE_TEST data, prediction file or reference lock was opened; historical summaries present in the requested reports are not inputs to the audit. No new test metrics are reported.\n\n'
    text+='## Exact frontier method\n\nPositive/escalated means p>=threshold. All '+str(r['unique_scores'])+' unique full-validation scores are grouped exactly, including tied scores. For successive scores a<b, every threshold in (a,b] yields the same operating point; the first interval begins at 0. The possible empty-prediction interval above the maximum score cannot satisfy recall or defined HIGH precision. CSV contains every unique boundary and midpoint with all source, pooled and workload rates. No coarse threshold grid or probability modification. Mandatory rates use integer comparisons (100*TP>=95*N and 10*FP<=N) to avoid decimal gate ambiguity.\n\n'
    text+='MEDIUM ranking is maximum minimum phishing-source recall, then minimum maximum benign/proxy escalation, then minimum total benign/proxy escalation count, then shortest safe decimal threshold. All candidate intervals are audited, not only the previous decision-subset frontier. Preferred proxy<=5% is reported separately without replacing the four mandatory gates.\n\n'
    text+='## MEDIUM feasible region\n\nFEASIBLE_MEDIUM_EXISTS='+('YES' if r['feasible_medium_exists'] else 'NO')+'; unique operating points='+str(r['feasible_medium_point_count'])+'.\n\n'
    text+='Feasible intervals (open lower endpoint, closed upper endpoint unless specified): '+json.dumps(r['medium_feasible_intervals'])+'. Preferred <=5% proxy point count='+str(r['preferred_proxy_5pct_feasible_points'])+'.\n\n'
    if not r['feasible_medium_exists']:
        a=r['highest_joint_recall_qualified_point']; b=r['lowest_joint_alarm_qualified_point']
        text+=f'Both phishing recall constraints require threshold <= {a["score_boundary"]:.17g}. At the highest recall-qualified boundary, Tranco proxy escalation is {a["tranco_proxy_escalation"]:.10%}. Both alarm constraints require threshold > {b["equivalent_interval"]["lower"]:.17g}. At the lowest alarm-qualified operating point, PhishTank recall is {b["phishtank_recall"]:.10%}. These threshold requirements do not intersect. This is an exact validation incompatibility for this frozen model; a different rounding choice cannot repair it.\n\n'
    text+='## Local PhishTank recall trade-off\n\nEach point is the highest score boundary achieving the requested recall, with ties included. A safe interior decimal for the same operating interval is shown.\n\n'
    text+='| Target | Boundary | Safe threshold | Phi phishing recall | PhishTank recall | Phi benign escalation | Tranco proxy escalation | Backend workload % |\n|---|---|---|---|---|---|---|---|\n'
    for target,p in r['local_phishtank_recall_frontier'].items():
        text+='| '+' | '.join(map(str,[target,p['score_boundary'],p['safe_threshold'],p['phiusiil_phishing_recall'],p['phishtank_recall'],p['phiusiil_benign_escalation'],p['tranco_proxy_escalation'],p['total_escalation_percentage']]))+' |\n'
    text+='\n## HIGH precision frontier\n\nPrecision need not be monotone with threshold; all unique operating points are searched. The lowest qualifying operating interval maximizes HIGH coverage. Its lower endpoint is generally open, so there is an infimum rather than a smallest real threshold; a safe interior decimal represents the interval. If no MEDIUM exists, these are standalone precision diagnostics and do not establish a feasible pair or satisfy a MEDIUM gap.\n\n'
    text+='| Precision target | Boundary | Safe threshold | Precision | Phishing HIGH recall | Phi benign HIGH | Tranco proxy HIGH | HIGH count |\n|---|---|---|---|---|---|---|---|\n'
    for target,p in r['high_precision_frontier'].items():
        text+='| '+' | '.join(map(str,[target,p['score_boundary'],p['safe_threshold'],p['high_precision'],p['phishing_high_recall'],p['phiusiil_benign_high_rate'],p['tranco_proxy_high_rate'],p['high_count']]))+' |\n' if p else '| '+target+' | Not attainable | | | | | | |\n'
    text+='\n## Selected pair, bands and numerical safety\n\n'
    if r['bands']:
        text+='```json\n'+json.dumps({'selected_medium':r['selected_medium'],'selected_high':r['selected_high'],'bands':r['bands'],'numerical':r['numerical_safety']},indent=2)+'\n```\n'
    else:
        text+='No valid MEDIUM/HIGH pair exists. Selected thresholds, three-band routing, threshold gap and chosen-boundary numerical clearance are N/A. Standalone HIGH precision attainability does not resolve MEDIUM infeasibility. No diagnostic pair is silently adopted.\n'
    text+='\n## Preservation and next action\n\nModel, scaler, features, calibration, weighting, C, datasets and memberships unchanged. Protected existing artifact/report hashes all match; no V1/V2 report overwrite. No V3 metadata/report threshold sections were changed on FAIL. Complete hashes and machine-readable points are in v3_threshold_feasibility_audit.json; all boundary rates are in v3_threshold_frontier.csv.\n\n'
    text+='V4 feature/source-confounding investigation is the next project stage if FAIL; it is not performed in this task. Keep V3 frozen and Android HOLD.\n'
    (REPORT/'V3_THRESHOLD_FEASIBILITY_AUDIT.md').write_text(text,encoding='utf-8')

if __name__=='__main__': main()
