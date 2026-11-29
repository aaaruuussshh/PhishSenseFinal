"""Bounded V4 feature ablation with within-label source diagnostics; offline only."""
import csv
import hashlib
import itertools
import json
import warnings
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import joblib
import numpy as np
from scipy.special import expit
from scipy.stats import ks_2samp
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .features_v3 import FEATURE_NAMES, extract_features
from .url_normalizer_v2 import normalize_url
from .pipeline_v3 import partition, membership, weights, source_metrics, evaluate
from .v3_threshold_feasibility import safe_representative

ROOT=Path(__file__).resolve().parents[1]; REPORT=ROOT/'reports'; ART=ROOT/'artifacts'
NAMES=list(FEATURE_NAMES)
SOURCES=['phiusiil_phishing','phiusiil_benign','phishtank_phishing','tranco_benign_proxy']
GROUPS={
 'LENGTH_GROUP':['url_length','hostname_length','path_length','query_length'],
 'GLOBAL_LEXICAL_COUNT_GROUP':['dot_count','hyphen_count','underscore_count','path_slash_count','digit_count','at_count','question_count','equals_count','ampersand_count','percent_count'],
 'RATIO_GROUP':['digit_ratio','special_char_ratio','hostname_to_url_length_ratio','path_to_url_length_ratio','query_to_url_length_ratio'],
 'HOST_STRUCTURE_GROUP':['hostname_dot_count','hostname_hyphen_count','hostname_digit_count','subdomain_depth','has_ip_hostname','has_punycode','has_explicit_port'],
 'PATH_QUERY_STRUCTURE_GROUP':['path_depth','query_parameter_count','encoded_character_count'],
 'ENTROPY_GROUP':['url_entropy','hostname_entropy'],
 'TOKEN_LENGTH_GROUP':['max_token_length','average_token_length'],
 'SECURITY_LEXICAL_GROUP':['suspicious_token_count','suspicious_token_ratio','uses_http_not_https','repeated_character_run_max']}
FIRST=['LENGTH_GROUP','RATIO_GROUP','TOKEN_LENGTH_GROUP','ENTROPY_GROUP','GLOBAL_LEXICAL_COUNT_GROUP','HOST_STRUCTURE_GROUP','PATH_QUERY_STRUCTURE_GROUP']
POLICY={
 'declared_at_utc':datetime.now(timezone.utc).isoformat(),'groups':GROUPS,'first_pass':FIRST,
 'model':'LogisticRegression lbfgs max_iter3000 tol1e-7 random_state42; unweighted TRAIN StandardScaler; fixed V3 SOURCE_STRATUM_BALANCED sample weights',
 'first_pass_C':.3,'splits':'Exact V3 TRAIN/VALIDATION; same V3 calibration-fit/decision domains seed43; no new split',
 'source_diagnostic':'Two within-label Logistic Regression diagnostics fixed C=.1 class_weight=balanced, fitted only on existing validation-fit domains and scored on disjoint decision domains. Ambiguous within-label multi-source rows excluded. Primary metric held-domain ROC-AUC; improvement means decrease >1e-6 in at least one task relative to FULL_37. Never an inference input.',
 'feature_source_rank':'Descending symmetric univariate ROC-AUC, then KS statistic, then absolute standardized mean difference, then frozen feature order. Label rank uses pooled symmetric AUC, then pooled abs SMD.',
 'bounded_pair_candidates':'Top 8 by max within-label source strength times (1 - max within-Phi/pooled label strength / .5), where strength=symmetric AUC-.5. Feature order breaks ties. Diagnostics predate any ablation results.',
 'LOO_condition':'Only if none of seven group removals has exact full-validation MEDIUM feasibility; 37 removals at C=.3.',
 'pair_condition':'Only if no group feasibility and at least one LOO removal lowers Tranco escalation at 95% PhishTank recall by >=.001 absolute; all 28 pairs among pre-ranked top8; no triples.',
 'medium':'Exhaustive unique-score frontier; ties grouped; mandatory each phishing-source recall>=.95 and each benign-source escalation<=.10 using integer comparisons; proxy<=.05 optional. Rank feasible points by max minimum phishing recall, min maximum benign/proxy rate, min total benign/proxy workload, shortest safe decimal.',
 'feature_acceptance':'Full-validation MEDIUM feasibility, PR-AUC degradation<=.01 versus frozen V3, no invariance regression, at least one within-label held-domain source AUC decrease>1e-6.',
 'feature_selection':'Fewest removed features, lowest max benign/proxy at ranked full-validation feasible point, highest min phishing recall, higher PR-AUC, frozen feature order.',
 'C_grid':[.03,.1,.3,1.], 'C_selection':'After features fixed: development gate first (decision HIGH precision and four source gates, plus full-validation four MEDIUM source gates), descending full-validation PR-AUC, lower full-validation Brier, smaller C.',
 'high':'Decision-only exact lowest precision>=.99 point above MEDIUM with gap>=.01; choose safe interior decimal; full-validation HIGH precision is diagnostic only without retuning.',
 'calibration':'After feature/C selection: sigmoid fit only on validation-fit; assess decision Brier and routing. Adopt positive slope only if Brier strictly improves and decision HIGH/full-and-decision source gates pass; no C/feature revision.',
 'numerical_clearance':'Chosen boundary farther than 100 float64 ULP from nearest validation score; record float32 clearance separately, no ONNX robustness claim.',
 'reference':'No reference CSV/predictions during investigation. Only if final feature/C/calibration/pair gates and invariance pass, freeze all configuration/model bytes then infer once; never tune afterward.',
 'onnx':'No ONNX export in this development investigation; optional conditional export deferred.',
 'proxy_label':'POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth; all existing sources development evidence; no new data',
}

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,v): (REPORT/name).write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def write_csv(name,rows):
    if not rows: return
    with (REPORT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def load_rows(name):
    p=ROOT/'data/processed_v3'/name
    with p.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
    for r in rows:r['label']=int(r['label'])
    return rows
def arrays(rows):
    return np.asarray([extract_features(r['canonical_url']) for r in rows],dtype=np.float32),np.asarray([r['label'] for r in rows]),membership(rows)

def frontier(y,p,m):
    s,inv=np.unique(p,return_inverse=True); g=np.zeros((len(s),7),dtype=np.int64)
    np.add.at(g,inv,np.column_stack((m,y,1-y,np.ones(len(y),dtype=int))))
    c=g[::-1].cumsum(axis=0)[::-1]; n=m.sum(axis=0); rates=c[:,:4]/n; lower=np.r_[0.,s[:-1]]
    ok=(c[:,0]*100>=95*n[0])&(c[:,2]*100>=95*n[2])&(c[:,1]*10<=n[1])&(c[:,3]*10<=n[3]); ix=np.flatnonzero(ok)
    def point(i):
        t=safe_representative(float(lower[i]),float(s[i]))
        return {'threshold':t,'score_boundary':float(s[i]),'interval_lower_open':float(lower[i]),'interval_upper_closed':float(s[i]),
                'source_rates':dict(zip(SOURCES,map(float,rates[i]))),'min_phishing_recall':float(min(rates[i,0],rates[i,2])),
                'max_benign_proxy_escalation':float(max(rates[i,1],rates[i,3])),
                'benign_proxy_count':int(c[i,5]),'backend_count':int(c[i,6]),'backend_percentage':float(100*c[i,6]/len(y)),
                'pooled_recall':float(c[i,4]/y.sum()),'precision':float(c[i,4]/c[i,6])}
    selected=None
    if len(ix):
        order=np.lexsort((ix,c[ix,5],np.maximum(rates[ix,1],rates[ix,3]),-np.minimum(rates[ix,0],rates[ix,2])))
        selected=point(int(ix[order[0]]))
    recall_allowed=np.flatnonzero(c[:,2]*100>=95*n[2])
    recall95=point(int(recall_allowed[-1]))
    return {'feasible_medium_exists':bool(len(ix)),'feasible_point_count':len(ix),
            'feasible_min_infimum':float(lower[ix[0]]) if len(ix) else None,'feasible_max_inclusive':float(s[ix[-1]]) if len(ix) else None,
            'selected_medium':selected,'phishtank_95_recall_point':recall95,'unique_operating_points':len(s)},(s,lower,c,rates)

def pair(y,p,m):
    fr,curve=frontier(y,p,m); med=fr['selected_medium']; high=None
    if med and med['threshold'] is not None:
        s,lower,c,rates=curve; t=med['threshold']
        qualified=np.flatnonzero((c[:,4]*100>=99*c[:,6])&(s>t+.01))
        for i in qualified:
            q=safe_representative(max(float(lower[i]),t+.01),float(s[i]))
            if q is not None:
                high={'threshold':q,'precision':float(c[i,4]/c[i,6]),'recall':float(c[i,4]/y.sum()),'count':int(c[i,6])};break
    return {'medium':med,'high':high,'frontier':fr,'supported':med is not None and high is not None}

def gate(y,p,m,t,h,require_high_precision=True):
    if t is None or h is None or h-t<.01:return False
    cnt=np.asarray([np.sum((p>=t)&m[:,j]) for j in range(4)]);n=m.sum(axis=0);hm=p>=h
    return bool(cnt[0]*100>=95*n[0] and cnt[2]*100>=95*n[2] and cnt[1]*10<=n[1] and cnt[3]*10<=n[3] and np.any(hm) and (not require_high_precision or np.sum(y[hm])*100>=99*np.sum(hm)))

def summary_values(v):
    v=v.astype(float); q=np.percentile(v,[10,50,90])
    return {'mean':float(v.mean()),'median':float(q[1]),'p10':float(q[0]),'p90':float(q[2])}
def contrast(x,a,b):
    va=x[a].astype(float);vb=x[b].astype(float); pooled=np.sqrt((va.var()+vb.var())/2)
    smd=float((vb.mean()-va.mean())/pooled) if pooled else 0.
    values=np.r_[va,vb]; target=np.r_[np.zeros(len(va)),np.ones(len(vb))]
    auc=float(roc_auc_score(target,values));ks=float(ks_2samp(va,vb,method='asymp').statistic)
    return {'a':summary_values(va),'b':summary_values(vb),'signed_smd_b_minus_a':smd,'abs_smd':abs(smd),'ks':ks,'auc_b_positive':auc,'symmetric_auc':max(auc,1-auc)}

def feature_diagnostics(x,y,m,frozen):
    ambiguous=m[:,0]&m[:,2]
    a=m[:,0]&~ambiguous;b=m[:,2]&~ambiguous
    ba=m[:,1]&~m[:,3];bb=m[:,3]&~m[:,1]
    phi=m[:,:2].any(axis=1)
    entries=[]
    coefs=frozen.named_steps['classifier'].coef_[0]
    for j,name in enumerate(NAMES):
        ph=contrast(x[:,j],a,b);bn=contrast(x[:,j],ba,bb)
        pl=contrast(x[:,j],phi&(y==0),phi&(y==1));full=contrast(x[:,j],y==0,y==1)
        source=max(ph['symmetric_auc'],bn['symmetric_auc'])-.5
        label=max(pl['symmetric_auc'],full['symmetric_auc'])-.5
        entries.append({'feature':name,'index':j,'phishing_source':ph,'benign_source':bn,'phiusiil_label':pl,'pooled_label':full,
                        'standardized_coefficient':float(coefs[j]),'confounding_score':source*(1-label/.5)})
    for key,field in [('phishing_source','phishing_source_rank'),('benign_source','benign_source_rank'),('pooled_label','label_signal_rank')]:
        ordered=sorted(entries,key=lambda e:(-e[key]['symmetric_auc'],-e[key]['ks'],-e[key]['abs_smd'],e['index']))
        for rank,e in enumerate(ordered,1):e[field]=rank
    for rank,e in enumerate(sorted(entries,key=lambda e:(-abs(e['standardized_coefficient']),e['index'])),1):e['coefficient_rank']=rank
    dump('v4_feature_diagnostics.json',{'features':entries,'ambiguous_phishing_memberships_excluded':int(ambiguous.sum()),'source_only_validated':True})
    flat=[]
    for e in entries:
        row={k:e[k] for k in ['feature','standardized_coefficient','coefficient_rank','phishing_source_rank','benign_source_rank','label_signal_rank','confounding_score']}
        for task in ['phishing_source','benign_source','phiusiil_label','pooled_label']:
            for side in ['a','b']:
                for metric,value in e[task][side].items():row[f'{task}_{side}_{metric}']=value
            for metric in ['signed_smd_b_minus_a','abs_smd','ks','auc_b_positive','symmetric_auc']:row[f'{task}_{metric}']=e[task][metric]
        flat.append(row)
    write_csv('v4_feature_diagnostics.csv',flat)
    return entries

def source_diagnostic(x,m,fit,decision):
    result={}
    for name,a,b in [('phishing',0,2),('benign',1,3)]:
        mask=np.logical_xor(m[:,a],m[:,b]);f=fit[mask[fit]];d=decision[mask[decision]]
        target=m[:,b].astype(int)
        clf=Pipeline([('scaler',StandardScaler()),('classifier',LogisticRegression(C=.1,class_weight='balanced',max_iter=3000,tol=1e-7,random_state=42))])
        clf.fit(x[f],target[f]);p=clf.predict_proba(x[d])[:,1];pred=p>=.5
        result[name]={'roc_auc':float(roc_auc_score(target[d],p)),'accuracy':float(accuracy_score(target[d],pred)),
                      'macro_f1':float(f1_score(target[d],pred,average='macro')),'fit_count':len(f),'decision_count':len(d),
                      'fit_source_counts':np.bincount(target[f]).tolist(),'decision_source_counts':np.bincount(target[d]).tolist(),
                      'ambiguous_rows_excluded':int(np.sum(m[:,a]&m[:,b])),'domain_overlap':0,'target':'source_b_not_phishing'}
    return result

def fit_model(x,y,w,c):
    model=Pipeline([('scaler',StandardScaler()),('classifier',LogisticRegression(C=c,max_iter=3000,tol=1e-7,random_state=42,solver='lbfgs'))])
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always',ConvergenceWarning);model.fit(x,y,classifier__sample_weight=w)
    assert not any(issubclass(warning.category,ConvergenceWarning) for warning in caught),'Nonconverged model'
    return model

def fixture_arrays(rows):
    roots=[];seen=set();variants=[];bases=[];canon=0
    for r in rows:
        base=r['canonical_url'];u=urlsplit(base)
        if u.path or u.query or '@' in u.netloc or u.port is not None or r['registered_domain'] in seen:continue
        seen.add(r['registered_domain']);roots.append(base)
        altered=[base+'/',urlunsplit((u.scheme,u.netloc.upper(),'','','')),base+'#fixture',urlunsplit((u.scheme,u.netloc+(':443' if u.scheme=='https' else ':80'),'','',''))]
        for v in altered:
            canon+=int(normalize_url(v)!=base);bases.append(extract_features(base));variants.append(extract_features(v))
        if len(roots)==1000:break
    return np.asarray(bases,dtype=np.float32),np.asarray(variants,dtype=np.float32),{'domain_count':len(roots),'fixture_count':len(variants),'canonical_disagreements':canon}

def calibrate(p,cal):
    if cal is None:return p
    q=np.clip(p,1e-7,1-1e-7);return expit(cal['slope']*np.log(q/(1-q))+cal['intercept'])
def invariance(model,indices,fixtures,cal=None,t=None,h=None):
    a,b,census=fixtures;a=a[:,indices];b=b[:,indices]
    feature_dis=int(np.sum(np.any(a!=b,axis=1)))
    pa=calibrate(model.predict_proba(a)[:,1],cal);pb=calibrate(model.predict_proba(b)[:,1],cal)
    routing=int(np.sum(((pa>=t).astype(int)+(pa>=h))!=((pb>=t).astype(int)+(pb>=h)))) if t is not None and h is not None else None
    result={**census,'feature_disagreements':feature_dis,'maximum_probability_delta':float(np.max(np.abs(pa-pb))),
            'routing_disagreements':routing,'four_transformations':['root_trailing_slash','hostname_case','fragment','default_port'],
            'fixtures_unlabelled_never_training_rows':True}
    result['pass']=census['domain_count']==1000 and census['canonical_disagreements']==0 and feature_dis==0 and np.array_equal(pa,pb) and routing in (None,0)
    return result

def main():
    assert not (REPORT/'v4_selection_policy.json').exists(),'Existing V4 run requires explicit recovery; never silently repeat reference'
    assert sorted(itertools.chain.from_iterable(GROUPS.values()))==sorted(NAMES)
    dump('v4_selection_policy.json',POLICY)
    manifest=json.loads((REPORT/'v3_split_manifest.json').read_text())
    for name,file in [('TRAIN','train.csv'),('VALIDATION','validation.csv')]:
        assert sha(ROOT/'data/processed_v3'/file)==manifest['splits'][name]['sha256']
    tr=load_rows('train.csv');va=load_rows('validation.csv');assert not ({r['registered_domain'] for r in tr}&{r['registered_domain'] for r in va})
    print('Exact frozen TRAIN/VALIDATION membership and hashes confirmed; extracting unchanged features.',flush=True)
    xt,yt,mt=arrays(tr);xv,yv,mv=arrays(va)
    fit,decision=partition(va,[.5,.5],43)
    roles=json.loads((REPORT/'v3_validation_role_manifest.json').read_text())
    for name,indices in [('calibration_fit',fit),('decision',decision)]:
        assert len(indices)==roles['roles'][name]['count']
        assert dict(zip(SOURCES,map(int,mv[indices].sum(axis=0))))==roles['roles'][name]['source_census']
    assert not ({va[i]['registered_domain'] for i in fit}&{va[i]['registered_domain'] for i in decision})
    w=weights(yt,mt,'SOURCE_STRATUM_BALANCED')
    frozen=joblib.load(ART/'phishsense_url_v3.joblib')['model'];base_p=frozen.predict_proba(xv)[:,1]
    with (REPORT/'v3_selected_validation_scores.csv').open(encoding='utf-8',newline='') as f:cache=np.asarray([float(r['probability']) for r in csv.DictReader(f)])
    assert np.array_equal(base_p,cache),'V3 validation scores not reproduced'
    from .evaluation import metrics
    base_metrics=metrics(yv,base_p);fixtures=fixture_arrays(tr)
    diagnoses=feature_diagnostics(xv,yv,mv,frozen)
    base_source=source_diagnostic(xv,mv,fit,decision)
    top8=[e['feature'] for e in sorted(diagnoses,key=lambda e:(-e['confounding_score'],e['index']))[:8]]
    dump('v4_pre_ablation_diagnostics.json',{'baseline_source_classifiers':base_source,'top8_pair_candidates':top8,
              'training_weight_sha256':hashlib.sha256(w.tobytes()).hexdigest(),'validation_subroles_reused':True})
    print('Within-label diagnostics complete; bounded pair candidates:',top8,flush=True)
    candidates=[];models={};predictions={}
    def experiment(name,removed,stage):
        ix=[j for j,n in enumerate(NAMES) if n not in removed]
        model=frozen if not removed else fit_model(xt[:,ix],yt,w,.3)
        p=base_p if not removed else model.predict_proba(xv[:,ix])[:,1]
        fr,_=frontier(yv,p,mv);met=metrics(yv,p)
        sd=base_source if not removed else source_diagnostic(xv[:,ix],mv,fit,decision)
        improved={key:base_source[key]['roc_auc']-sd[key]['roc_auc']>1e-6 for key in ['phishing','benign']}
        threshold=fr['selected_medium']['threshold'] if fr['selected_medium'] else fr['phishtank_95_recall_point']['threshold']
        inv=invariance(model,ix,fixtures,t=threshold,h=min(1.,threshold+.1))
        eligible=bool(removed) and fr['feasible_medium_exists'] and met['pr_auc']>=base_metrics['pr_auc']-.01 and inv['pass'] and any(improved.values())
        entry={'name':name,'stage':stage,'removed_features':list(removed),'feature_count':len(ix),'C':.3,'pooled':met,
               'frontier':fr,'source_classifiers':sd,'source_separability_improved':improved,'invariance':inv,'acceptable_feature_set':eligible}
        candidates.append(entry);models[name]=model;predictions[name]=p
        joblib.dump({'model':model,'retained_v3_indices':ix,'removed_features':list(removed)},ART/f'v4_ablation_{name.lower()}.joblib')
        np.save(REPORT/f'v4_validation_predictions_{name.lower()}.npy',p)
        dump('v4_ablation_checkpoint.json',candidates)
        print(name,'feasible',fr['feasible_medium_exists'],'points',fr['feasible_point_count'],'AP',met['pr_auc'],'source improved',improved,'eligible',eligible,flush=True)
        return entry
    experiment('A0_FULL_37',[],'baseline')
    for number,group in enumerate(FIRST,1):experiment('A'+str(number)+'_MINUS_'+group,GROUPS[group],'group')
    group_feasible=[e for e in candidates if e['stage']=='group' and e['frontier']['feasible_medium_exists']]
    loo_run=False;pair_run=False
    if not group_feasible:
        loo_run=True
        for j,name in enumerate(NAMES):experiment('L'+str(j)+'_MINUS_'+name,[name],'leave_one_out')
        base_proxy=candidates[0]['frontier']['phishtank_95_recall_point']['source_rates'][SOURCES[3]]
        material=any(base_proxy-e['frontier']['phishtank_95_recall_point']['source_rates'][SOURCES[3]]>=.001 for e in candidates if e['stage']=='leave_one_out')
        if material:
            pair_run=True
            for j,names in enumerate(itertools.combinations(top8,2)):experiment('P'+str(j)+'_MINUS_'+'_AND_'.join(names),list(names),'pair')
    acceptable=[e for e in candidates if e['acceptable_feature_set']]
    selected=None;selected_model=None;cal=None;final_pair=None;final_metrics=None;ref=None;final_inv=None;c_grid=[]
    if acceptable:
        def feature_rank(e):
            p=e['frontier']['selected_medium']
            return (len(e['removed_features']),p['max_benign_proxy_escalation'],-p['min_phishing_recall'],-e['pooled']['pr_auc'],[NAMES.index(n) for n in e['removed_features']])
        selected=min(acceptable,key=feature_rank);removed=selected['removed_features'];ix=[j for j,n in enumerate(NAMES) if n not in removed]
        schema=json.loads((ART/'feature_schema_v3.json').read_text());schema['schema_version']='url-v4';schema['feature_count']=len(ix)
        schema['feature_order']=[NAMES[j] for j in ix];schema['features']=[dict(schema['features'][j],index=k) for k,j in enumerate(ix)]
        schema['provenance']={'parent':'url-v3','retained_v3_indices':ix,'removed_features':removed,'new_features_added':False,'normalizer':'frozen url_normalizer_v2','selected_ablation':selected['name']}
        (ART/'feature_schema_v4.json').write_text(json.dumps(schema,indent=2)+'\n',encoding='utf-8')
        fitted_grid={};grid_preds={}
        print('Feature set selected:',removed,'starting C grid from scratch.',flush=True)
        for c in [.03,.1,.3,1.]:
            model=fit_model(xt[:,ix],yt,w,c);p=model.predict_proba(xv[:,ix])[:,1]
            pd=pair(yv[decision],p[decision],mv[decision]);t=pd['medium']['threshold'] if pd['medium'] else None;h=pd['high']['threshold'] if pd['high'] else None
            passed=gate(yv[decision],p[decision],mv[decision],t,h) and gate(yv,p,mv,t,h,require_high_precision=False)
            met=metrics(yv,p);fr,_=frontier(yv,p,mv)
            c_grid.append({'C':c,'pooled_full_validation':met,'full_validation_frontier':fr,'decision_pair':pd,'development_pair_gate':passed})
            fitted_grid[c]=model;grid_preds[c]=p
            print('V4 C',c,'decision+full pair gate',passed,'AP',met['pr_auc'],flush=True)
        cg=min(c_grid,key=lambda e:(not e['development_pair_gate'],-e['pooled_full_validation']['pr_auc'],e['pooled_full_validation']['brier_score'],e['C']))
        selected_model=fitted_grid[cg['C']];raw=grid_preds[cg['C']]
        q=np.clip(raw[fit],1e-7,1-1e-7);platt=LogisticRegression(C=1e6,max_iter=2000,tol=1e-9).fit(np.log(q/(1-q))[:,None],yv[fit])
        candidate_cal={'method':'sigmoid_on_logit','slope':float(platt.coef_[0,0]),'intercept':float(platt.intercept_[0]),'epsilon':1e-7}
        cp=calibrate(raw,candidate_cal);cal_pair=pair(yv[decision],cp[decision],mv[decision])
        ct=cal_pair['medium']['threshold'] if cal_pair['medium'] else None;ch=cal_pair['high']['threshold'] if cal_pair['high'] else None
        cal_gate=gate(yv[decision],cp[decision],mv[decision],ct,ch) and gate(yv,cp,mv,ct,ch,require_high_precision=False)
        raw_brier=metrics(yv[decision],raw[decision])['brier_score'];cal_brier=metrics(yv[decision],cp[decision])['brier_score']
        adopt=candidate_cal['slope']>0 and cal_brier<raw_brier and cal_gate
        cal=candidate_cal if adopt else None;p=cp if adopt else raw;final_pair=cal_pair if adopt else cg['decision_pair']
        t=final_pair['medium']['threshold'] if final_pair['medium'] else None;h=final_pair['high']['threshold'] if final_pair['high'] else None
        final_inv=invariance(selected_model,ix,fixtures,cal,t,h)
        valid=gate(yv[decision],p[decision],mv[decision],t,h) and gate(yv,p,mv,t,h,require_high_precision=False) and final_inv['pass'] and metrics(yv,p)['pr_auc']>=base_metrics['pr_auc']-.01
        clearance={'medium':float(np.min(np.abs(p-t))),'high':float(np.min(np.abs(p-h)))} if t is not None and h is not None else None
        if clearance:valid=valid and clearance['medium']>100*np.spacing(t) and clearance['high']>100*np.spacing(h)
        final_metrics={'full_validation':evaluate(yv,p,mv,t,h),'decision_validation':evaluate(yv[decision],p[decision],mv[decision],t,h),
                       'calibration_comparison':{'raw_decision_brier':raw_brier,'sigmoid_decision_brier':cal_brier,'sigmoid_parameters':candidate_cal,'sigmoid_development_gate':cal_gate,'adopted':adopt},
                       'clearance':clearance,'development_gate':valid,'C':cg['C'],'calibration_method':'SIGMOID' if adopt else 'NONE'}
        dump('v4_selected_validation_metrics.json',final_metrics)
        # Configuration and model bytes freeze before any possible reference access.
        config={'model_version':'phishsense-url-v4','schema_version':'url-v4','feature_count':len(ix),'retained_v3_indices':ix,
                'removed_features':removed,'C':cg['C'],'weighting':'SOURCE_STRATUM_BALANCED','calibration':cal,
                'threshold_medium':t if valid else None,'threshold_high':h if valid else None,
                'diagnostic_decision_threshold_medium':t,'diagnostic_decision_threshold_high':h,'development_gate':bool(valid),
                'android_deployment':'HOLD','fresh_external_validation_required':True,'frozen_at_utc':datetime.now(timezone.utc).isoformat()}
        joblib.dump({'model':selected_model,'calibration':cal,'retained_v3_indices':ix,'schema_version':'url-v4'},ART/'phishsense_url_v4.joblib')
        config['model_sha256']=sha(ART/'phishsense_url_v4.joblib');config['schema_sha256']=sha(ART/'feature_schema_v4.json')
        dump('v4_frozen_configuration.json',config)
        (ART/'model_metadata_v4.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
        if valid:
            path=REPORT/'v4_reference_test_lock.json'
            lock={'status':'FROZEN_BEFORE_REFERENCE','configuration_sha256':sha(REPORT/'v4_frozen_configuration.json'),'evaluation_count':0}
            with path.open('x',encoding='utf-8') as f:json.dump(lock,f,indent=2)
            refpath=ROOT/'data/processed_v3/internal_reference_test.csv'
            assert sha(refpath)==manifest['splits']['INTERNAL_REFERENCE_TEST']['sha256']
            test=load_rows('internal_reference_test.csv');xe,ye,me=arrays(test)
            lock['status']='REFERENCE_INFERENCE_STARTED';dump('v4_reference_test_lock.json',lock)
            pe=calibrate(selected_model.predict_proba(xe[:,ix])[:,1],cal)
            ref=evaluate(ye,pe,me,t,h);ref['evaluation_count']=1
            dump('v4_internal_reference_metrics.json',ref)
            lock.update(status='COMPLETED_ONCE',evaluation_count=1,result_sha256=sha(REPORT/'v4_internal_reference_metrics.json'));dump('v4_reference_test_lock.json',lock)
            print('Frozen V4 internal reference evaluated once. No post-reference tuning.',flush=True)
    summary={'baseline_validation':base_metrics,'baseline_within_label_source_classifiers':base_source,'feature_diagnostics':diagnoses,
             'candidates':candidates,'group_feasible_candidates':[e['name'] for e in group_feasible],'leave_one_out_run':loo_run,'pair_search_run':pair_run,
             'pair_search_count':sum(e['stage']=='pair' for e in candidates),'top8_pair_candidates':top8,
             'selected_feature_candidate':selected,'C_grid':c_grid,'final_validation':final_metrics,'final_pair':final_pair,
             'final_invariance':final_inv,'reference':ref,'onnx_export':False,'onnx_path':None,
             'verdict':'V4_DEVELOPMENT_PASS_FRESH_EXTERNAL_REQUIRED' if final_metrics and final_metrics['development_gate'] else 'V4_HOLD' if selected else 'FEATURE_ABLATION_INSUFFICIENT',
             'reference_touched':ref is not None,'train_validation_membership_identical':True,
             'top_phishing_source_separators':[e['feature'] for e in sorted(diagnoses,key=lambda e:e['phishing_source_rank'])[:8]],
             'top_benign_source_separators':[e['feature'] for e in sorted(diagnoses,key=lambda e:e['benign_source_rank'])[:8]],
             'top_label_signal_features':[e['feature'] for e in sorted(diagnoses,key=lambda e:e['label_signal_rank'])[:8]]}
    dump('v4_validation_metrics.json',summary)
    flat=[]
    for e in candidates:
        f=e['frontier'];rates=(f['selected_medium'] or f['phishtank_95_recall_point'])['source_rates']
        flat.append({'experiment':e['name'],'stage':e['stage'],'removed_features':'|'.join(e['removed_features']),'feature_count':e['feature_count'],'C':e['C'],
                     'PR_AUC':e['pooled']['pr_auc'],'Brier':e['pooled']['brier_score'],'FEASIBLE_MEDIUM_EXISTS':f['feasible_medium_exists'],
                     'FEASIBLE_POINT_COUNT':f['feasible_point_count'],'FEASIBLE_MIN_INFIMUM':f['feasible_min_infimum'],'FEASIBLE_MAX_INCLUSIVE':f['feasible_max_inclusive'],
                     **rates,'phishing_source_AUC':e['source_classifiers']['phishing']['roc_auc'],'benign_source_AUC':e['source_classifiers']['benign']['roc_auc'],
                     'source_separability_improved':any(e['source_separability_improved'].values()),'invariance_pass':e['invariance']['pass'],'acceptable_feature_set':e['acceptable_feature_set']})
    write_csv('v4_ablation_results.csv',flat)
    preservation=json.loads((REPORT/'v4_preservation_manifest.json').read_text());preservation['after']={name:sha(ROOT/name) for name in preservation['before']}
    preservation['all_preserved']=preservation['after']==preservation['before'];assert preservation['all_preserved'],'Historical file changed'
    dump('v4_preservation_manifest.json',preservation)
    write_reports(summary)
    print('V4 COMPLETE:',summary['verdict'],'protected files preserved',len(preservation['before']),flush=True)

def jsonblock(v):return '\n```json\n'+json.dumps(v,indent=2,allow_nan=False)+'\n```\n'
def write_reports(r):
    diagnostic='# V4 within-label source-confounding audit\n\nAll inputs are frozen V3 VALIDATION URL-string features. Tranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign. No URL opened, DNS, WHOIS or fresh source.\n\n'
    diagnostic+='Within-label source comparisons exclude ambiguous same-label multi-source rows. Positive source B is PhishTank for phishing and Tranco for benign. SMD=(B mean-A mean)/sqrt((population var A+var B)/2), zero for equal constant features. KS uses scipy asymptotic statistic. Symmetric AUC=max(AUC,1-AUC). PhiUSIIL label contrast and pooled label contrast use phishing positive; pooled labels include proxy negatives. All 37 features are reported; constant features have AUC .5. Ranks are descriptive, not evidence that a large coefficient causes failure.\n\n'
    for task,title in [('phishing_source','PhiUSIIL phishing vs PhishTank phishing'),('benign_source','PhiUSIIL benign vs Tranco proxy')]:
        diagnostic+='## '+title+'\n\n| Feature | A mean/median/p10/p90 | B mean/median/p10/p90 | Signed SMD | KS | Source AUC | Symmetric AUC |\n|---|---|---|---|---|---|---|\n'
        for e in r['feature_diagnostics']:
            c=e[task];av='/'.join(f'{c["a"][k]:.6g}' for k in ['mean','median','p10','p90']);bv='/'.join(f'{c["b"][k]:.6g}' for k in ['mean','median','p10','p90'])
            diagnostic+='| '+ ' | '.join(map(str,[e['feature'],av,bv,c['signed_smd_b_minus_a'],c['ks'],c['auc_b_positive'],c['symmetric_auc']]))+' |\n'
    diagnostic+='\n## Label discrimination and frozen V3 coefficient ranks\n\n| Feature | V3 standardized coefficient | Coefficient rank | Phishing source rank | Benign source rank | Label rank | Phi label abs SMD / symmetric AUC | Pooled label abs SMD / symmetric AUC |\n|---|---|---|---|---|---|---|---|\n'
    for e in sorted(r['feature_diagnostics'],key=lambda e:e['coefficient_rank']):
        diagnostic+='| '+' | '.join(map(str,[e['feature'],e['standardized_coefficient'],e['coefficient_rank'],e['phishing_source_rank'],e['benign_source_rank'],e['label_signal_rank'],str(e['phiusiil_label']['abs_smd'])+' / '+str(e['phiusiil_label']['symmetric_auc']),str(e['pooled_label']['abs_smd'])+' / '+str(e['pooled_label']['symmetric_auc'])]))+' |\n'
    diagnostic+='\n## Held-domain within-label source classifiers\n'+jsonblock(r['baseline_within_label_source_classifiers'])
    diagnostic+='\nAll candidate source AUC/accuracy/macro-F1 values are in v4_validation_metrics.json. Diagnostics are fitted on existing validation-fit domains and scored on decision domains; they never predict phishing or enter production. Any AUC decrease does not establish causal removal of all source shortcuts.\n'
    (REPORT/'V4_SOURCE_CONFOUNDING_AUDIT.md').write_text(diagnostic,encoding='utf-8')
    ablation='# V4 bounded feature ablation\n\nTranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign. Exact frozen V3 TRAIN/VALIDATION hashes and memberships are retained.\n\n'
    ablation+='## Predeclared experiment and selection policy\n'+jsonblock(POLICY)
    ablation+='\n## Results\n\n| Candidate | Removed features | Full-validation feasible points | PR-AUC | Brier | Phishing source AUC | Benign source AUC | Acceptable |\n|---|---|---|---|---|---|---|---|\n'
    for e in r['candidates']:
        ablation+='| '+' | '.join(map(str,[e['name'],','.join(e['removed_features']) or 'none',e['frontier']['feasible_point_count'],e['pooled']['pr_auc'],e['pooled']['brier_score'],e['source_classifiers']['phishing']['roc_auc'],e['source_classifiers']['benign']['roc_auc'],e['acceptable_feature_set']]))+' |\n'
    ablation+='\nAll exact frontier summaries, recall/workload operating points and per-candidate source classifier metrics/invariance checks are in v4_validation_metrics.json. csv feasible-min values are infima with open lower endpoints. Ties are processed as a group. No coarse threshold grid. Security lexical features are retained in every first-pass group experiment. LOO/pair branches run only under their declared conditions.\n'
    ablation+='\nSelected feature experiment: '+str(r['selected_feature_candidate']['name'] if r['selected_feature_candidate'] else None)+'. LOO run='+str(r['leave_one_out_run'])+'; pair run='+str(r['pair_search_run'])+'; pair count='+str(r['pair_search_count'])+'.\n'
    ablation+='\nThis is repeated development selection on observed validation data, not fresh independent evidence. Candidate multiplicity and domain-level collection dependence limit causal/generalization claims. Removing a group does not isolate a single feature effect. Coefficient magnitude alone is not a removal criterion.\n'
    (REPORT/'V4_FEATURE_ABLATION.md').write_text(ablation,encoding='utf-8')
    report='# PhishSense URL ML V4 development investigation\n\n**'+r['verdict']+'**. Android remains HOLD. No ONNX export or fresh external collection in this task.\n\n'
    report+='110 preexisting model/schema/metadata/report/prediction/source/test files and TRAIN/VALIDATION CSV bytes were frozen before investigation and verified unchanged. Historical reference report bytes are hashed opaquely for preservation, not used in selection. Reference CSV/predictions remain unopened until the conditional final freeze stage. Full V3 schema extraction and normalization are unchanged; reduced sets merely select columns. No new features, synthetic labeled data, source weighting or model family changes.\n\n'
    report+='Source separation is measured within label, correcting the label/source mixture limitation of the generic V3 source classifier. Fractional multi-source weighting exactly reuses V3 TRAIN-only weights. TRAIN-only unweighted scaling and Logistic Regression use the same fitting parameters; A0 uses the exact saved V3 model and reproduces its score cache bit-for-bit.\n\n'
    report+='## Feature decision\n'+jsonblock({'selected_feature_candidate':r['selected_feature_candidate'],'top8_pair_candidates':r['top8_pair_candidates'],'group_feasible_candidates':r['group_feasible_candidates']})
    report+='\n## C grid after feature selection\n'+jsonblock(r['C_grid'])
    report+='\n## Calibration and final validation\n'+jsonblock(r['final_validation'])+'\n## Final decision-selected pair\n'+jsonblock(r['final_pair'])+'\n## Representation invariance\n'+jsonblock(r['final_invariance'])
    report+='\nFinal threshold selection uses only the fixed validation decision rows. The four MEDIUM source gates also pass full validation; HIGH precision is gated on decision rows as specified in Step 15. Full-validation HIGH precision is reported as a diagnostic without retuning. Calibration fits only on the separate validation-fit domains after feature/C selection. Empirical precision/recall are corpus estimates, not population or deployment guarantees.\n'
    if r['reference']:
        report+='\n## Frozen internal reference evaluation exactly once\n'+jsonblock(r['reference'])
        report+='\nReference is already observed development evidence, not pristine external validation. No post-reference changes to features/C/calibration/thresholds.\n'
    else:report+='\n## Internal reference\n\nNOT TOUCHED: no fully accepted frozen V4 deployment pair. No new test metrics.\n'
    report+='\n## Next action\n\n'+('Separate fresh unseen external validation before deployment; legitimate deep-link coverage is still missing.' if r['final_validation'] and r['final_validation']['development_gate'] else 'Keep all baselines frozen. Feature ablation alone has not produced an accepted final V4 operating pair; review reported evidence before any additional feature/source experiment.')+'\n'
    (REPORT/'URL_ML_V4_REPORT.md').write_text(report,encoding='utf-8')

if __name__=='__main__':main()
