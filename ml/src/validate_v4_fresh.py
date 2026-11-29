"""Frozen lexical external evaluation. No fitting and no URL/network client."""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import joblib
import numpy as np
from scipy.stats import ks_2samp
from . import pipeline_v4 as v
from .dataset import registered_domain
from .features_v3 import extract_features
from .pipeline_v3 import pct

OUT=v.ROOT/'data/external/v4_fresh'
MET=v.REPORT/'v4_fresh_external_metrics.json'
MAN=v.REPORT/'v4_fresh_preservation_manifest.json'
POL=v.REPORT/'v4_fresh_external_policy.json'


def dump(path,value):path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def freeze():
    if MAN.exists():return
    protected=list((v.ROOT/'artifacts').glob('*'))+list(v.REPORT.glob('*'))
    protected += [v.ROOT/'src'/n for n in ['features_v3.py','url_normalizer.py','url_normalizer_v2.py','dataset.py']]
    protected += list((v.ROOT/'data').glob('processed*/*.csv'))
    before={str(p.relative_to(v.ROOT)):v.sha(p) for p in protected if p.is_file()}
    dump(MAN,{'utc':datetime.now(timezone.utc).isoformat(),'before':before})
    dump(POL,{'utc':datetime.now(timezone.utc).isoformat(),'medium':.1629,'high':.6888,
        'openphish_recall_min':.95,'iscx_escalation_max':.10,'iscx_stronger_target':.05,
        'iscx_high_concern_above':.01,'openphish_min_rows':500,'openphish_min_domains':300,
        'global_development':'Union of all processed V1/V2/V3 TRAIN, VALIDATION and TEST/INTERNAL_REFERENCE_TEST rows; V4 reuses V3. Frozen V4 canonicalization applied to prior canonical URLs.',
        'source_shift_rule':'SEVERE_SHIFT if two-sample KS>=.5 or absolute escalation-rate difference>=.20; MODERATE_SHIFT if KS>=.2 or rate difference>=.05; otherwise NO_MAJOR_SHIFT. Descriptive, never tuning.',
        'network':'Only source downloader requests official dataset endpoints. Evaluation module has no network client. Offline bundled PSL; no evaluated URL requests.',
        'onnx':'Only after complete fresh PASS. No metadata/schema modification on FAIL or incomplete evaluation.'})


def development():
    paths=sorted((v.ROOT/'data').glob('processed*/*.csv'))
    domains=set();canonical=set();counts={};cache={}
    for path in paths:
        n=0
        with path.open(encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f):
                raw=row.get('canonical_url',row.get('url'))
                if raw not in cache:cache[raw]=v.normalize_url(raw)
                u=cache[raw];canonical.add(u);domains.add(row['registered_domain']);n+=1
        counts[str(path.relative_to(v.ROOT))]=n
    (OUT/'global_development_registered_domains.txt').write_text('\n'.join(sorted(domains))+'\n',encoding='utf-8')
    info={'split_rows':counts,'domain_count':len(domains),'canonical_url_count':len(canonical),
        'v4_membership':'Exact V3 splits; already included','domain_set_sha256':v.sha(OUT/'global_development_registered_domains.txt'),
        'all_prior_split_files_included':True,'prior_reference_read_only_for_overlap_not_model_evaluation':True}
    return domains,canonical,info


def clean(raw,domains,prior,other=set()):
    info={'raw_rows':len(raw),'valid_rows':0,'invalid_rows':0,'duplicates_removed':0,
          'exact_canonical_development_overlap':0,'development_domain_overlap_removed':0,
          'openphish_domain_overlap_removed':0}
    seen=set();result=[]
    for value in raw:
        try:u=v.normalize_url(value);d=registered_domain(u)
        except ValueError:info['invalid_rows']+=1;continue
        info['valid_rows']+=1
        if u in seen:info['duplicates_removed']+=1;continue
        seen.add(u)
        if u in prior:info['exact_canonical_development_overlap']+=1
        if d in domains:info['development_domain_overlap_removed']+=1;continue
        assert u not in prior,'Canonical overlap must also share a development domain'
        if d in other:info['openphish_domain_overlap_removed']+=1;continue
        result.append({'canonical_url':u,'registered_domain':d})
    info.update(final_rows=len(result),unique_registered_domains=len({r['registered_domain'] for r in result}),
                remaining_development_domain_overlap=len({r['registered_domain'] for r in result}&domains),
                remaining_exact_canonical_development_overlap=len({r['canonical_url'] for r in result}&prior))
    return result,info


def score(rows,bundle):
    x=np.asarray([extract_features(r['canonical_url']) for r in rows],dtype=np.float32)[:,bundle['retained_v3_indices']]
    return x,bundle['model'].predict_proba(x)[:,1]


def routing(p):
    n=len(p)
    return {'count':n,'LOW':int(np.sum(p<.1629)), 'MEDIUM':int(np.sum((p>=.1629)&(p<.6888))),
        'HIGH':int(np.sum(p>=.6888)),'escalation_rate':float(np.mean(p>=.1629)) if n else None,
        'high_rate':float(np.mean(p>=.6888)) if n else None,'score_percentiles':pct(p)}


def errors(x,p,positive):
    # Positive: missed LOW vs caught. Benign: escalated vs LOW.
    a=p<.1629 if positive else p>=.1629;b=~a;names=[v.NAMES[j] for j in BUNDLE['retained_v3_indices']]
    if not a.any() or not b.any():return {'comparison_unavailable':True,'group_a_count':int(a.sum()),'group_b_count':int(b.sum())}
    result=[]
    for j,name in enumerate(names):
        z=x[:,j].astype(float);za=z[a];zb=z[b];sd=np.sqrt((za.var()+zb.var())/2)
        result.append({'feature':name,'group_a_mean':float(za.mean()),'group_b_mean':float(zb.mean()),
            'group_a_median':float(np.median(za)),'group_b_median':float(np.median(zb)),
            'signed_smd_a_minus_b':float((za.mean()-zb.mean())/sd) if sd else 0.,
            'ks':float(ks_2samp(za,zb,method='asymp').statistic)})
    return {'group_a':'OpenPhish LOW' if positive else 'ISCX escalated','group_b':'OpenPhish MEDIUM/HIGH' if positive else 'ISCX LOW',
            'group_a_count':int(a.sum()),'group_b_count':int(b.sum()),
            'feature_comparisons':sorted(result,key=lambda e:-abs(e['signed_smd_a_minus_b']))}


def save_scores(name,rows,p):
    with (OUT/(name+'_scores.csv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['canonical_url','registered_domain','probability','band']);w.writeheader()
        for row,q in zip(rows,p):w.writerow({**row,'probability':float(q),'band':'LOW' if q<.1629 else 'MEDIUM' if q<.6888 else 'HIGH'})


def shift(a,b):
    ks=float(ks_2samp(a,b,method='asymp').statistic);delta=float(np.mean(a>=.1629)-np.mean(b>=.1629))
    flag='SEVERE_SHIFT' if ks>=.5 or abs(delta)>=.2 else 'MODERATE_SHIFT' if ks>=.2 or abs(delta)>=.05 else 'NO_MAJOR_SHIFT'
    return {'classification':flag,'ks':ks,'escalation_rate_difference':delta,'external':routing(a),'development':routing(b)}


def preservation():
    m=json.loads(MAN.read_text());m['after']={p:v.sha(v.ROOT/p) for p in m['before']}
    m['all_unchanged']=m['after']==m['before'];assert m['all_unchanged'];dump(MAN,m);return True


def report(r):
    text='# V4 fresh external validation\n\n**'+r['fresh_external_validation']+'**; Android remains HOLD.\n\n'
    text+='Official provenance: [OpenPhish Community Feed](https://openphish.com/phishing_feeds.html), [UNB/CIC ISCX-URL2016](https://www.unb.ca/cic/datasets/url-2016.html). The OpenPhish official-domain feed redirects to its own publisher repository, also linked directly by its official feed page; this is the publisher distribution, not a third-party mirror.\n\n'
    text+='OpenPhish is fresh external phishing evidence. ISCX-URL2016 benign URLs are an independent historical benign deep-link benchmark. Historical benign labels do not prove every URL remains benign today. URLs were evaluated only as inert strings. No source was used to tune V4.\n\n'
    text+='## Method and frozen gates\n'+v.jsonblock(json.loads(POL.read_text()))
    text+='\n## Source provenance, census and overlap exclusions\n'+v.jsonblock({'development':r['development'],'openphish':r['openphish'],'iscx':r['iscx']})
    text+='\nExact canonical overlap counts are diagnostic subsets of development-domain exclusions, not additional removal counts. Duplicates are removed first; domain exclusions next. Every external retained row has zero prior-development domain and canonical overlap. No paths or queries are replaced by roots. Registered domains use the frozen offline PSL including private suffixes.\n'
    text+='\n## Error analysis\n'+v.jsonblock(r['error_analysis'])
    text+='\n## Source shift\n'+v.jsonblock(r['source_shift'])
    text+='\n## Invariance and decision\n'+v.jsonblock({k:r[k] for k in ['invariance','gates','fresh_external_validation','balanced_external_high_precision_diagnostic','strong_5_percent_benign_target','high_false_alert_concern','frozen_artifacts_unchanged','onnx','blockers']})
    text+='\n## Limitations\n\nSingle feed snapshot, domain clusters and historical benign labels limit inference to wider deployment. A small OpenPhish sample is explicitly SAMPLE_LIMITED even if its routing gate passes. No unqualified pooled HIGH precision is reported; the balanced diagnostic assumes equal phishing/benign class weights. Source shift cutoffs are descriptive and declared before inference. No URLs were browsed, resolved or queried. No retraining, normalization/token/feature/threshold changes, backend or Android edits. No repair after seeing results.\n'
    (v.REPORT/'V4_FRESH_EXTERNAL_VALIDATION.md').write_text(text,encoding='utf-8')


def main():
    global BUNDLE
    OUT.mkdir(parents=True,exist_ok=True);freeze()
    BUNDLE=joblib.load(v.ART/'phishsense_url_v4.joblib')
    config=json.loads((v.REPORT/'v4_frozen_configuration.json').read_text())
    assert config['threshold_medium']==.1629 and config['threshold_high']==.6888 and config['C']==1.0 and config['calibration'] is None
    domains,prior,dev=development()
    prov=json.loads((OUT/'openphish_provenance.json').read_text());assert prov['status']==200
    raw=(OUT/'openphish_community_feed.txt').read_text(encoding='utf-8-sig').splitlines()
    op,oc=clean(raw,domains,prior);xo,po=score(op,BUNDLE);save_scores('openphish',op,po)
    oc['sample_status']='SAMPLE_LIMITED' if len(op)<500 or oc['unique_registered_domains']<300 else 'ADEQUATE_MINIMUM'
    train=v.load_rows('train.csv');fixtures=v.fixture_arrays(train)
    inv=v.invariance(BUNDLE['model'],BUNDLE['retained_v3_indices'],fixtures,t=.1629,h=.6888)
    va=v.load_rows('validation.csv');xv,yv,mv=v.arrays(va);pv=BUNDLE['model'].predict_proba(xv[:,BUNDLE['retained_v3_indices']])[:,1]
    shifts={'openphish_vs_phishtank_validation':shift(po,pv[mv[:,2]])}
    iscx=None;ei=None;pi=None
    benign=OUT/'iscx_benign_original.txt'
    if benign.exists():
        ip=json.loads((OUT/'iscx_benign_provenance.json').read_text())
        assert ip['official_source_verified'] and ip['sha256']==v.sha(benign)
        rawb=benign.read_text(encoding='utf-8-sig').splitlines();br,bc=clean(rawb,domains,prior,{x['registered_domain'] for x in op})
        xi,pi=score(br,BUNDLE);save_scores('iscx_benign',br,pi)
        mask={'path_only':[],'query_only':[],'path_and_query':[],'root_like':[],'any_query':[],'any_path':[]}
        for row in br:
            u=urlsplit(row['canonical_url']);a=bool(u.path);b=bool(u.query)
            for k,value in [('path_only',a and not b),('query_only',b and not a),('path_and_query',a and b),('root_like',not a and not b),('any_query',b),('any_path',a)]:mask[k].append(value)
        iscx={'provenance':ip,'census':bc,'routing':routing(pi),'subgroups':{k:routing(pi[np.asarray(z,dtype=bool)]) for k,z in mask.items()}}
        ei=errors(xi,pi,False)
        shifts.update(iscx_vs_phiusiil_benign_validation=shift(pi,pv[mv[:,1]]),iscx_vs_tranco_proxy_validation=shift(pi,pv[mv[:,3]]))
    opgate=bool(np.sum(po>=.1629)*100>=95*len(po))
    igate=bool(np.sum(pi>=.1629)*10<=len(pi)) if pi is not None and len(pi) else None
    zero=oc['remaining_development_domain_overlap']==0 and (iscx is None or iscx['census']['remaining_development_domain_overlap']==0)
    verdict='FAIL' if not opgate or igate is False or not inv['pass'] or not zero else 'INCOMPLETE' if iscx is None else 'PASS'
    r={'evaluation_utc':datetime.now(timezone.utc).isoformat(),'development':dev,
        'openphish':{'provenance':prov,'census':oc,'routing':routing(po)},'iscx':iscx,
        'error_analysis':{'openphish':errors(xo,po,True),'iscx':ei},'source_shift':shifts,
        'invariance':inv,'gates':{'openphish':opgate,'iscx_benign':igate,'zero_development_domain_overlap':zero,'invariance':inv['pass']},
        'fresh_external_validation':verdict,'balanced_external_high_precision_diagnostic':float(np.mean(po>=.6888)/(np.mean(po>=.6888)+np.mean(pi>=.6888))) if pi is not None else None,
        'strong_5_percent_benign_target':bool(np.mean(pi>=.1629)<=.05) if pi is not None else None,
        'high_false_alert_concern':bool(np.mean(pi>=.6888)>.01) if pi is not None else None,
        'frozen_artifacts_unchanged':preservation(),'onnx':{'export':False,'path':None,'max_probability_delta':None,'routing_disagreements':None},
        'blockers':(['Official ISCX benign source unavailable: browse.php returns HTTP403 Registration required. Upload original official benign file or supply authorized registration information.'] if iscx is None else [])}
    dump(MET,r);report(r)
    print(json.dumps({'openphish':r['openphish'],'gates':r['gates'],'fresh_external_validation':verdict,'iscx_available':iscx is not None,'invariance':inv},indent=2))


if __name__=='__main__':main()
