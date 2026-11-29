"""Observed Common Crawl failure diagnosis only. No fitting or deployment edits."""
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import urlsplit
import joblib
import numpy as np
from scipy.special import expit
from scipy.stats import ks_2samp,wasserstein_distance
from . import pipeline_v4 as v
from . import validate_v4_fresh as f

R=v.REPORT;A=v.ART


def stats(z):
    q=np.percentile(z,[10,25,50,75,90,99])
    return dict(zip(['mean','p10','p25','median','p75','p90','p99'],map(float,[z.mean(),*q])))


def buckets(z,intervals):
    return {name:int(np.sum((z>=lo)&(z<=hi))) for name,lo,hi in intervals}


def main():
    assert not (R/'V4_FRESH_BENIGN_FAILURE_AUDIT.md').exists(),'Never overwrite a historical audit'
    paths=[p for d in [R,A] for p in d.glob('*') if p.is_file()]
    paths += [v.ROOT/'src'/n for n in ['features.py','features_v2.py','features_v3.py','url_normalizer.py','url_normalizer_v2.py','dataset.py']]
    paths += [v.ROOT/'data/processed_v3'/n for n in ['train.csv','validation.csv']]
    paths += [f.OUT/'commoncrawl_benign_scores.csv']
    before={str(p.relative_to(v.ROOT)):v.sha(p) for p in paths}
    bundle=joblib.load(A/'phishsense_url_v4.joblib');model=bundle['model']
    ix=bundle['retained_v3_indices'];names=[v.NAMES[j] for j in ix];lookup={n:j for j,n in enumerate(names)}
    schema=json.loads((A/'feature_schema_v4.json').read_text());meta=json.loads((A/'model_metadata_v4.json').read_text())
    assert schema['feature_order']==names and len(ix)==30 and bundle['calibration'] is None
    assert meta['C']==1 and meta['threshold_medium']==.1629 and meta['threshold_high']==.6888
    with (f.OUT/'commoncrawl_benign_scores.csv').open(encoding='utf-8',newline='') as file:rows=list(csv.DictReader(file))
    x=np.asarray([v.extract_features(row['canonical_url']) for row in rows],dtype=np.float32)[:,ix]
    p=model.predict_proba(x)[:,1];saved=np.asarray([float(row['probability']) for row in rows])
    reproduced=np.array_equal(p,saved) and (int(np.sum(p<.1629)),int(np.sum((p>=.1629)&(p<.6888))),int(np.sum(p>=.6888)))==(0,4,4460)
    assert reproduced,'STOP: failure not reproduced'
    print('Failure reproduced bit-for-bit: 0 LOW / 4 MEDIUM / 4460 HIGH.',flush=True)
    tr=[row for row in v.load_rows('train.csv') if row['label']==0]
    va=[row for row in v.load_rows('validation.csv') if row['label']==0]
    xt=np.asarray([v.extract_features(row['canonical_url']) for row in tr],dtype=np.float32)[:,ix]
    xv=np.asarray([v.extract_features(row['canonical_url']) for row in va],dtype=np.float32)[:,ix]
    mt=v.membership(tr);mv=v.membership(va)
    sources={'PhiUSIIL_BENIGN_VALIDATION':xv[mv[:,1]],'TRANCO_PROXY_VALIDATION':xv[mv[:,3]],'COMMONCRAWL_BENIGN':x}
    summaries={source:{n:stats(z[:,j].astype(float)) for j,n in enumerate(names)} for source,z in sources.items()}
    shifts=[]
    for source,z in sources.items():
        if source=='COMMONCRAWL_BENIGN':continue
        for j,n in enumerate(names):
            a=x[:,j].astype(float);b=z[:,j].astype(float);sd=np.sqrt((a.var()+b.var())/2);delta=a.mean()-b.mean()
            shifts.append({'feature':n,'development_source':source,'commoncrawl_mean':float(a.mean()),'development_mean':float(b.mean()),
                'signed_smd_commoncrawl_minus_development':float(delta/sd) if sd else None,
                'smd_constant_case':'identical_constants' if not sd and delta==0 else 'different_constants' if not sd else None,
                'ks':float(ks_2samp(a,b,method='asymp').statistic),'wasserstein':float(wasserstein_distance(a,b))})
    v.write_csv('v4_commoncrawl_feature_shift.csv',shifts)
    shift_rank=sorted(names,key=lambda n:(-max(e['ks'] for e in shifts if e['feature']==n),-max(abs(e['signed_smd_commoncrawl_minus_development'] or 0) for e in shifts if e['feature']==n),lookup[n]))
    scaler=model.named_steps['scaler'];classifier=model.named_steps['classifier'];coef=classifier.coef_[0];intercept=float(classifier.intercept_[0])
    z=scaler.transform(x);con=z*coef;logit=model.decision_function(x)
    reconstruction=np.sum(con,axis=1)+intercept
    assert np.allclose(logit,reconstruction,atol=1e-10,rtol=1e-13)
    contributions=[];row_records=[];top3=Counter()
    for k,row in enumerate(rows):
        positive=[j for j in np.argsort(-con[k],kind='stable') if con[k,j]>0]
        negative=[j for j in np.argsort(con[k],kind='stable') if con[k,j]<0]
        top3.update(positive[:3])
        row_records.append({'canonical_url':row['canonical_url'],'registered_domain':row['registered_domain'],
            'intercept':intercept,'logit':float(logit[k]),'probability':float(p[k]),
            'top_positive_features':'|'.join(names[j] for j in positive[:5]),
            'top_negative_features':'|'.join(names[j] for j in negative[:5]),
            **{n:float(con[k,j]) for j,n in enumerate(names)}})
    v.write_csv('v4_commoncrawl_contributions.csv',row_records)
    for j,n in enumerate(names):
        contributions.append({'feature':n,'coefficient':float(coef[j]),'mean_contribution':float(con[:,j].mean()),
            'median_contribution':float(np.median(con[:,j])),'mean_positive_part':float(np.maximum(con[:,j],0).mean()),
            'mean_negative_part':float(np.minimum(con[:,j],0).mean()),'top3_positive_percentage':100*top3[j]/len(x)})
    positive_rank=sorted(contributions,key=lambda e:-e['mean_positive_part'])[:15]
    negative_rank=sorted(contributions,key=lambda e:e['mean_negative_part'])[:15]
    def structure(z):
        path=z[:,lookup['path_length']];query=z[:,lookup['query_length']];depth=z[:,lookup['path_depth']]
        return {'count':len(z),'has_path':int(np.sum(path>0)),'has_query':int(np.sum(query>0)),
            'has_path_and_query':int(np.sum((path>0)&(query>0))),'root_like':int(np.sum((path==0)&(query==0))),
            'path_rate':float(np.mean(path>0)),'query_rate':float(np.mean(query>0)),
            'path_length_buckets':buckets(path,[('0',0,0),('1-10',1,10),('11-30',11,30),('31-60',31,60),('61-120',61,120),('>120',121,np.inf)]),
            'query_length_buckets':buckets(query,[('0',0,0),('1-20',1,20),('21-50',21,50),('51-100',51,100),('>100',101,np.inf)]),
            'path_depth_buckets':buckets(depth,[('0',0,0),('1',1,1),('2',2,2),('3-4',3,4),('>=5',5,np.inf)])}
    coverage={'PHIUSIIL_BENIGN_TRAIN':structure(xt[mt[:,1]]),'TRANCO_PROXY_TRAIN':structure(xt[mt[:,3]]),
        'POOLED_UNIQUE_BENIGN_TRAIN':structure(xt),'COMMONCRAWL':structure(x)}
    path=x[:,lookup['path_length']]>0;query=x[:,lookup['query_length']]>0
    subgroups={}
    for key,mask in [('ROOT_LIKE',~path&~query),('HAS_PATH',path),('HAS_QUERY',query),('HAS_PATH_AND_QUERY',path&query)]:
        subgroups[key]={'routing':f.routing(p[mask]),'feature_distributions':{n:stats(x[mask,j].astype(float)) for j,n in enumerate(names)}}
    low,high=np.percentile(xt.astype(float),[1,99],axis=0);ood=(x<low)|(x>high);oodcount=ood.sum(axis=1)
    ood_info={'feature_ranges':[{ 'feature':n,'train_benign_p01':float(low[j]),'train_benign_p99':float(high[j]),
        'commoncrawl_outside_percentage':float(100*ood[:,j].mean())} for j,n in enumerate(names)],
        'row_ood_count_buckets':buckets(oodcount,[('0',0,0),('1-2',1,2),('3-5',3,5),('6-10',6,10),('>10',11,np.inf)]),
        'diagnostic_only':True,'constant_range_policy':'Any different value outside a degenerate [p01,p99] range counts as OOD.'}
    token_counts=Counter();occurrences=Counter()
    vocab=set(schema['suspicious_token_vocabulary'])
    for k,row in enumerate(rows):
        tokens=[t.lower() for t in re.findall(r'[A-Za-z0-9]+',row['canonical_url'].split('://',1)[1]) if t.lower() in vocab]
        assert len(tokens)==x[k,lookup['suspicious_token_count']]
        token_counts.update(set(tokens));occurrences.update(tokens)
    tokens={'vocabulary_url_counts':{n:token_counts[n] for n in schema['suspicious_token_vocabulary']},
        'occurrence_counts':{n:occurrences[n] for n in schema['suspicious_token_vocabulary']},
        'urls_with_any_suspicious_token':int(np.sum(x[:,lookup['suspicious_token_count']]>0)),
        'suspicious_count_distribution':dict(Counter(map(int,x[:,lookup['suspicious_token_count']])))}
    median=np.median(xt,axis=0).astype(float);median_con=((median-scaler.mean_)/scaler.scale_)*coef
    single=[]
    for j,n in enumerate(names):
        cp=expit(logit-con[:,j]+median_con[j]);single.append({'feature':n,'training_benign_median':float(median[j]),
            'HIGH_rate':float(np.mean(cp>=.6888)),'escalation_rate':float(np.mean(cp>=.1629)),
            'HIGH_count':int(np.sum(cp>=.6888)),'escalation_count':int(np.sum(cp>=.1629))})
    single.sort(key=lambda e:(e['HIGH_rate'],e['escalation_rate'],lookup[e['feature']]))
    groups={'LENGTH':v.GROUPS['LENGTH_GROUP'],'PATH_QUERY_STRUCTURE':v.GROUPS['PATH_QUERY_STRUCTURE_GROUP'],
        'ENTROPY':v.GROUPS['ENTROPY_GROUP'],'TOKEN_LENGTH':v.GROUPS['TOKEN_LENGTH_GROUP'],
        'RATIOS':v.GROUPS['RATIO_GROUP'],'SECURITY_LEXICAL':v.GROUPS['SECURITY_LEXICAL_GROUP']}
    group_results=[]
    for name,features in groups.items():
        js=[lookup[n] for n in features];cp=expit(logit-con[:,js].sum(axis=1)+median_con[js].sum())
        group_results.append({'group':name,'features':features,'HIGH_rate':float(np.mean(cp>=.6888)),
            'escalation_rate':float(np.mean(cp>=.1629)),'HIGH_count':int(np.sum(cp>=.6888))})
    group_results.sort(key=lambda e:(e['HIGH_rate'],e['escalation_rate']))
    after={name:v.sha(v.ROOT/name) for name in before};assert before==after,'Frozen historical input changed'
    r={'utc':datetime.now(timezone.utc).isoformat(),'failure_reproduced':reproduced,'prediction_max_delta':float(np.max(np.abs(p-saved))),
        'routing':f.routing(p),'feature_distributions':summaries,'feature_shifts':shifts,'top_feature_shifts':shift_rank,
        'contribution_summary':contributions,'top15_positive':positive_rank,'top15_negative':negative_rank,
        'intercept':intercept,'logit_distribution':stats(logit),'logit_reconstruction_max_delta':float(np.max(np.abs(logit-reconstruction))),
        'subgroups':subgroups,'coverage':coverage,'ood':ood_info,'tokens':tokens,
        'single_counterfactuals':single,'group_counterfactuals':group_results,
        'counterfactual_method':'Replace only specified feature contribution by frozen coefficient times standardized TRAIN-benign feature median. Intercept and all other contributions remain frozen. Correlated features may become inconsistent; diagnostic sensitivity, not valid alternate URLs or causal effects.',
        'preservation':{'before':before,'after':after,'all_unchanged':True},'observed_source_status':'DIAGNOSTIC_ONLY; no longer untouched external validation'}
    v.dump('v4_fresh_benign_failure_audit.json',r)
    report='# Frozen V4 fresh benign failure audit\n\n**FROZEN_FAILED_EXTERNAL**. Diagnostic analysis of already observed Common Crawl legitimate evidence. No training, tuning, ONNX, Android/backend edits or historical-report overwrites.\n\n'
    report+='## Reproduction\n'+v.jsonblock({k:r[k] for k in ['failure_reproduced','prediction_max_delta','routing','intercept','logit_distribution','logit_reconstruction_max_delta']})
    report+='\n## Benign feature distributions, all 30 features\n'+v.jsonblock(summaries)
    report+='\n## Feature shifts\n'+v.jsonblock({'rank_rule':'Descending maximum KS vs either validation-benign source, then maximum abs SMD, then schema order. Wasserstein is in original feature units, not comparable across features. SMD uses pooled population SD.','rank':shift_rank,'shifts':shifts})
    report+='\n## Frozen logistic decomposition\n'+v.jsonblock({'intercept':intercept,'all_features':contributions,'top15_positive_by_mean_positive_part':positive_rank,'top15_negative_by_mean_negative_part':negative_rank})
    report+='\nPer-URL contributions, top five strictly positive/negative features, intercept/logit/score are in `v4_commoncrawl_contributions.csv`. Top-3 percentages count strictly positive contributors only, stable schema-order tie breaks. Contributions sum in log-odds space; sigmoid saturation hides very large margins. Feature contributions depend on correlated predictors and the scaler reference, and are not independently causal.\n'
    report+='\n## Deep-link subgroups\n'+v.jsonblock(subgroups)
    report+='\nSubgroups overlap: HAS_PATH_AND_QUERY is the intersection of HAS_PATH/HAS_QUERY. ROOT_LIKE has neither meaningful path nor query after frozen normalization.\n'
    report+='\n## Benign TRAIN coverage and OOD\n'+v.jsonblock({'coverage':coverage,'ood':ood_info})
    report+='\nTRAIN benign summaries use unique rows pooled, plus source memberships separately; no phishing features were inspected for this training-coverage audit. Central p01–p99 ranges are descriptive, not an OOD detector.\n'
    report+='\n## Frozen suspicious-token audit\n'+v.jsonblock(tokens)
    report+='\n## Counterfactual contribution neutralization\n'+v.jsonblock({'method':r['counterfactual_method'],'single':single,'groups':group_results})
    report+='\n## Preservation and limits\n\nAll '+str(len(before))+' historical files/model/schema/metadata/reports/saved predictions and frozen extractor/normalizer inputs remained byte-identical. SHA checks are in `v4_fresh_benign_failure_audit.json`. The benchmark contains 4,464 URLs clustered in 405 domains and has been observed; it cannot be reused as pristine external confirmation. No URL was fetched, resolved, or browsed. Counterfactuals are arithmetic diagnostics only and no altered model was saved.\n'
    (R/'V4_FRESH_BENIGN_FAILURE_AUDIT.md').write_text(report,encoding='utf-8')
    print(json.dumps({'top_shifts':shift_rank[:10],'positive':positive_rank[:10],'coverage':coverage,'tokens':tokens,'single':single[:8],'groups':group_results,'ood':ood_info['row_ood_count_buckets'],'logits':stats(logit)},indent=2),flush=True)


if __name__=='__main__':main()
