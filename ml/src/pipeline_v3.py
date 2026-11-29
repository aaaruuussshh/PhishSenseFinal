"""Offline, isolated V3 experiment. Reference scoring is protected by an on-disk lock."""
import csv
import gzip
import hashlib
import io
import json
import time
import warnings
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import joblib
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.exceptions import ConvergenceWarning

from .features_v3 import FEATURE_NAMES, extract_features, feature_schema
from .url_normalizer_v2 import normalize_url
from .dataset import registered_domain
from .evaluation import metrics

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'reports'
SOURCES = ['phiusiil_phishing', 'phiusiil_benign', 'phishtank_phishing', 'tranco_benign_proxy']
SCHEMES = ['UNIFORM_ROWS', 'CLASS_BALANCED', 'SOURCE_STRATUM_BALANCED']
CS = [.003, .01, .03, .1, .3]
POLICY = {
    'declared_at_utc': datetime.now(timezone.utc).isoformat(), 'seed': 42,
    'C_grid': CS, 'weighting_schemes': SCHEMES, 'train_fit_only': True,
    'scaler': 'Unweighted TRAIN StandardScaler shared across schemes to isolate estimator weighting; TRAIN estimator sample_weight only.',
    'multi_provenance_weight': 'Fractional attribution 1/k to each of k source strata; inverse fractional stratum totals, mean row weight 1. Approximately equal attributed weight; actual totals reported.',
    'split': 'Best of 128 seeded global domain permutations by squared row/source allocation deviation; no model predictions used. 70/15/15.',
    'validation': 'Domain-disjoint 50/50 calibration-fit and decision subsets. All selection on decision; full validation gate confirmation also required.',
    'medium': 'Highest unique decision score with recall >=.95 on EACH phishing source. This minimizes benign escalation among recall-qualified points. Require EACH benign/proxy escalation <=.10. Prefer proxy<=.05. Midpoint below that boundary preserving decisions. No forced deployment threshold.',
    'high': 'Lowest decision boundary with pooled empirical precision>=.99 and gap>=.01, nonempty HIGH; midpoint when legal. Full validation precision>=.99 required.',
    'calibration': 'Positive-slope sigmoid on logit fitted only on calibration-fit. Adopt only if decision Brier improves >=.0001 and >=1% relative, ECE does not worsen, saturation increase<=.01, each source Brier increase<=.001, and no source escalation rate worsens >.001 at its recall-qualified frontier.',
    'selection': 'Gate-qualified candidates first; prefer proxy<=.05; minimize max benign/proxy frontier escalation, then pooled Brier, then descending PR-AUC, then saturation, smaller C, scheme order. If none qualify retain best research candidate by same order with null deployment thresholds.',
    'acceptance': {'phishing_source_recall_min': .95, 'benign_source_escalation_max': .10, 'preferred_proxy_escalation_max': .05, 'domain_overlap': 0, 'invariance_disagreements': 0, 'high_precision_min': .99, 'gap_min': .01},
    'reference': 'Exactly one inference after model/configuration/diagnostic and deployment thresholds frozen. No post-reference tuning.',
    'tranco_role': 'POPULAR_DOMAIN_BENIGN_PROXY, not verified benign; already observed DEVELOPMENT TRAINING / VALIDATION DATA; top100000 existing snapshot only',
    'no_network': True,
}

def dump(name, value):
    path = REPORT / name
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def pct(p):
    names = ['min','p01','p05','p10','p25','p50','p75','p90','p95','p99','max']
    return dict(zip(names, map(float, np.percentile(p, [0,1,5,10,25,50,75,90,95,99,100])))) if len(p) else None

def corpus():
    groups = defaultdict(list)
    census = {'raw_rows': {}, 'invalid_rows': Counter(), 'source_role': 'DEVELOPMENT TRAINING / VALIDATION DATA',
              'tranco_label_semantics': POLICY['tranco_role'], 'label_mapping': {'PhiUSIIL 0':1,'PhiUSIIL 1':0},
              'source_sha256': {}, 'tranco_rank_limit':100000}
    known_phish = set()
    def add(raw, label, source):
        try:
            url = normalize_url(raw)
            domain = registered_domain(url)
        except ValueError:
            census['invalid_rows'][source] += 1
            return
        groups[url].append((label, source, domain))
        if label: known_phish.add(domain)
    path = ROOT/'data/raw/PhiUSIIL_Phishing_URL_Dataset.csv'
    census['source_sha256']['phiusiil'] = sha(path)
    with path.open(encoding='utf-8-sig', newline='') as f:
        n=0
        for row in csv.DictReader(f):
            n+=1
            if row['label'] not in ('0','1'): raise ValueError('Unexpected original label')
            label = 1-int(row['label'])
            add(row['URL'], label, SOURCES[0 if label else 1])
        census['raw_rows']['phiusiil']=n
    path = ROOT/'data/external/phishtank/online-valid.csv.gz'
    census['source_sha256']['phishtank'] = sha(path)
    n=eligible=0
    with gzip.open(path, 'rt', encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            n+=1
            if row['verified'].lower()=='yes' and row['online'].lower()=='yes':
                eligible+=1
                add(row['url'], 1, SOURCES[2])
    census['raw_rows']['phishtank']=n
    census['phishtank_verified_online_rows']=eligible
    # This is the existing published domain-root proxy representation, not invented deep links.
    path=ROOT/'data/external/tranco/top-1m.csv.zip'
    census['source_sha256']['tranco']=sha(path)
    collisions=0
    with zipfile.ZipFile(path) as z:
        with z.open('top-1m.csv') as binary:
            for rank, domain in csv.reader(io.TextIOWrapper(binary,encoding='utf-8')):
                if int(rank)>100000: break
                try:
                    if any(c in domain for c in '/:@?#'): raise ValueError('Invalid listed domain')
                    url=normalize_url('https://'+domain+'/')
                    rd=registered_domain(url)
                except ValueError:
                    census['invalid_rows'][SOURCES[3]]+=1
                    continue
                if rd in known_phish:
                    collisions+=1
                    continue
                groups[url].append((0,SOURCES[3],rd))
    census['raw_rows']['tranco']=100000
    census['tranco_phishing_domain_collisions_removed']=collisions
    records=[]; cross=within=conflicts=conflict_rows=0
    for url, entries in sorted(groups.items()):
        if len({e[0] for e in entries})>1:
            conflicts+=1; conflict_rows+=len(entries); continue
        provenance=sorted({e[1] for e in entries})
        cross+=len(provenance)-1
        within+=len(entries)-len(provenance)
        records.append({'canonical_url':url,'registered_domain':entries[0][2], 'label':entries[0][0],
                        'source':'|'.join(provenance), 'source_role':'DEVELOPMENT TRAINING / VALIDATION DATA',
                        'label_semantics':'POPULAR_DOMAIN_BENIGN_PROXY' if SOURCES[3] in provenance else 'SOURCE_PROVIDED_LABEL'})
    census.update(cross_source_duplicates_removed=cross, within_source_duplicates_removed=within,
                  conflicting_urls_removed=conflicts, conflicting_rows_removed=conflict_rows,
                  unique_rows=len(records), unique_domains=len({r['registered_domain'] for r in records}),
                  retained_source_memberships={s:sum(s in r['source'].split('|') for r in records) for s in SOURCES},
                  provenance_counting='Per-source counts include each canonical row belonging to that source; pooled counts count each row once.')
    return records,census

def membership(records):
    return np.asarray([[s in r['source'].split('|') for s in SOURCES] for r in records], dtype=bool)

def partition(records, fractions, seed):
    domains=sorted({r['registered_domain'] for r in records}); lookup={d:i for i,d in enumerate(domains)}
    ids=np.asarray([lookup[r['registered_domain']] for r in records])
    m=membership(records)
    counts=np.zeros((len(domains),5)); np.add.at(counts,ids,np.column_stack((np.ones(len(records)),m)))
    rng=np.random.default_rng(seed); total=counts.sum(axis=0); best=None
    for _ in range(128):
        order=rng.permutation(len(domains)); cumulative=counts[order].cumsum(axis=0)
        cuts=[int(np.searchsorted(cumulative[:,0],sum(fractions[:j])*len(records)))+1 for j in range(1,len(fractions))]
        chunks=np.split(order,cuts)
        allocation=np.asarray([counts[c].sum(axis=0)/total for c in chunks])
        loss=float(np.sum((allocation-np.asarray(fractions)[:,None])**2))
        if best is None or loss<best[0]: best=(loss,chunks)
    domain_split=np.empty(len(domains),dtype=int)
    for k,c in enumerate(best[1]): domain_split[c]=k
    return [np.flatnonzero(domain_split[ids]==k) for k in range(len(fractions))]

def source_metrics(y,p,m,medium=None,high=None):
    result={}
    for j,s in enumerate(SOURCES):
        q=p[m[:,j]]; t=y[m[:,j]]
        result[s]={'count':len(q), 'score_percentiles':pct(q), 'raw_binary_at_0_5_positive_rate':float(np.mean(q>=.5)),
                   'recall_at_0_5':float(np.mean(q>=.5)) if j in (0,2) else None,
                   'FPR_at_0_5':float(np.mean(q>=.5)) if j==1 else None,
                   'brier':float(np.mean((q-t)**2)),
                   'escalation_rate':float(np.mean(q>=medium)) if medium is not None else None,
                   'high_alert_rate':float(np.mean(q>=high)) if high is not None else None,
                   'bands':{ 'LOW':int(np.sum(q<medium)), 'MEDIUM':int(np.sum((q>=medium)&(q<high))), 'HIGH':int(np.sum(q>=high))} if medium is not None and high is not None else None,
                   'label_semantics':'POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth' if j==3 else 'SOURCE_PROVIDED_LABEL'}
    return result

def reliability(y,p):
    bins=[]; ece=0.
    for k in range(10):
        mask=(p>=k/10)&((p<(k+1)/10) if k<9 else (p<=1))
        if not np.any(mask): continue
        pred=float(p[mask].mean()); observed=float(y[mask].mean()); n=int(mask.sum())
        ece+=n/len(p)*abs(pred-observed)
        bins.append({'lower':k/10,'upper':(k+1)/10,'count':n,'mean_score':pred,'observed_phishing_fraction':observed})
    return {'ece_10_equal_width':ece,'bins':bins,'saturation_fraction':float(np.mean((p<=1e-6)|(p>=1-1e-6))),
            'exact_zero_count':int(np.sum(p==0)), 'exact_one_count':int(np.sum(p==1))}

def frontier(y,p,m):
    # Descending unique score groups preserve ties exactly.
    order=np.argsort(-p,kind='stable'); sortedp=p[order]
    ends=np.r_[np.flatnonzero(np.diff(sortedp)!=0),len(p)-1]
    scores=sortedp[ends]; counts=m[order].cumsum(axis=0)[ends]; rates=counts/m.sum(axis=0)
    qualified=(rates[:,0]>=.95)&(rates[:,2]>=.95)
    idx=int(np.flatnonzero(qualified)[0])
    medium=float(scores[idx])
    if idx+1<len(scores): medium=float((scores[idx]+scores[idx+1])/2)
    ok=bool(rates[idx,1]<=.10 and rates[idx,3]<=.10)
    tp=np.cumsum(y[order])[ends]; precision=tp/(ends+1)
    hi=np.flatnonzero((precision>=.99)&(scores>=medium+.01))
    high=float(scores[hi[-1]]) if len(hi) else None
    if high is not None:
        h=int(hi[-1])
        if h+1<len(scores) and (scores[h]+scores[h+1])/2>=medium+.01:
            high=float((scores[h]+scores[h+1])/2)
    # Compact frontier retains every change in a source count, as a CSV separately.
    return {'medium_supported':ok,'medium':medium if ok else None,'high':high if ok else None,
            'diagnostic_recall_frontier_medium':medium,'diagnostic_high':high,
            'source_rates_at_recall_frontier':dict(zip(SOURCES,map(float,rates[idx]))),
            'preferred_proxy_5pct':bool(rates[idx,3]<=.05), 'pair_supported':ok and high is not None,
            'thresholds_exhaustively_searched':len(scores)}, (scores,rates,precision)

def weights(y,m,scheme):
    if scheme=='UNIFORM_ROWS': return np.ones(len(y))
    if scheme=='CLASS_BALANCED': return len(y)/(2*np.bincount(y)[y])
    frac=m/m.sum(axis=1,keepdims=True)
    w=np.sum(frac*(len(y)/(4*frac.sum(axis=0))),axis=1)
    return w/w.mean()

def platt_predict(p,cal):
    if cal is None: return p
    q=np.clip(p,1e-7,1-1e-7)
    return expit(cal['slope']*np.log(q/(1-q))+cal['intercept'])

def evaluate(y,p,m,medium,high):
    return {'pooled_at_0_5':metrics(y,p), 'per_source':source_metrics(y,p,m,medium,high),
            'medium_threshold':medium,'high_threshold':high,'reliability':reliability(y,p)}

def acceptance(y,p,m,medium,high):
    if medium is None or high is None or high-medium<.01: return False
    rates=[float(np.mean(p[m[:,j]]>=medium)) for j in range(4)]
    high_mask=p>=high
    return bool(rates[0]>=.95 and rates[2]>=.95 and rates[1]<=.10 and rates[3]<=.10 and
                np.any(high_mask) and y[high_mask].mean()>=.99)

def invariance(records,model,cal,medium,high):
    roots=[]
    for r in records:
        u=urlsplit(r['canonical_url'])
        if not u.path and not u.query and '@' not in u.netloc and u.port is None:
            roots.append(r['canonical_url'])
            if len(roots)==1000: break
    variants=[]; disagreements=Counter(); maxdelta=0.
    for base in roots:
        u=urlsplit(base)
        changed=[base+'/',urlunsplit((u.scheme,u.netloc.upper(),'','','')),base+'#fixture',
                 urlunsplit((u.scheme,u.netloc+(':443' if u.scheme=='https' else ':80'),'','',''))]
        xb=np.asarray(extract_features(base),dtype=np.float32)
        pb=float(platt_predict(model.predict_proba(xb[None])[:,1],cal)[0])
        for name,v in zip(['root_slash','host_case','fragment','default_port'],changed):
            xv=np.asarray(extract_features(v),dtype=np.float32)
            pv=float(platt_predict(model.predict_proba(xv[None])[:,1],cal)[0])
            maxdelta=max(maxdelta,abs(pb-pv))
            if normalize_url(v)!=base or not np.array_equal(xb,xv) or pb!=pv:
                disagreements[name]+=1
            if medium is not None and high is not None:
                if (int(pb>=medium)+int(pb>=high))!=(int(pv>=medium)+int(pv>=high)): disagreements['routing']+=1
            variants.append(v)
    return {'domains':len(roots),'fixture_count':len(variants),'disagreements':dict(disagreements),
            'maximum_probability_delta':maxdelta,'pass':len(roots)==1000 and not disagreements,
            'fixtures_unlabelled_never_used_for_fitting':True},variants

def aggregate(x):
    return {name:{'mean':float(x[:,j].astype(float).mean()),'std':float(x[:,j].astype(float).std()),
                  'percentiles':pct(x[:,j]),'zero_fraction':float(np.mean(x[:,j]==0))} for j,name in enumerate(FEATURE_NAMES)} if len(x) else None

def main():
    # Refuse accidental repeated experiments and reference scoring.
    if (REPORT/'v3_reference_test_lock.json').exists(): raise RuntimeError('V3 reference lock exists; no rerun permitted')
    if (REPORT/'v3_selection_policy.json').exists(): raise RuntimeError('V3 policy already exists; explicit recovery required')
    dump('v3_selection_policy.json',POLICY)
    print('PREDECLARED policy saved. Loading existing real data.',flush=True)
    records,census=corpus(); dump('v3_data_census.json',census)
    print('Corpus:',census['unique_rows'],'Source memberships:',census['retained_source_memberships'],flush=True)
    splits=partition(records,[.7,.15,.15],42)
    splitnames=['TRAIN','VALIDATION','INTERNAL_REFERENCE_TEST']; manifest={'role':'INTERNAL_REFERENCE_TEST is development reference, not fresh external evidence','splits':{}}
    folder=ROOT/'data/processed_v3'; folder.mkdir(exist_ok=False)
    for name,indices in zip(splitnames,splits):
        rows=[records[i] for i in indices]; m=membership(rows)
        p=folder/(name.lower()+'.csv')
        with p.open('w',encoding='utf-8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0])); writer.writeheader(); writer.writerows(rows)
        manifest['splits'][name]={'count':len(rows),'domains':len({r['registered_domain'] for r in rows}),
                                 'source_census':dict(zip(SOURCES,map(int,m.sum(axis=0)))), 'phishing_count':sum(r['label'] for r in rows),'sha256':sha(p)}
    domains=[{records[i]['registered_domain'] for i in a} for a in splits]
    manifest['overlap']={'train_validation':len(domains[0]&domains[1]),'train_test':len(domains[0]&domains[2]),'validation_test':len(domains[1]&domains[2])}
    assert not any(manifest['overlap'].values())
    tr,va,te=splits
    valrows=[records[i] for i in va]
    fit,decision=partition(valrows,[.5,.5],43)
    manifest['validation_roles']={'calibration_fit_count':len(fit),'decision_count':len(decision),'domain_overlap':0}
    dump('v3_split_manifest.json',manifest)
    print('Splits locked:',{k:v['count'] for k,v in manifest['splits'].items()},flush=True)
    # Test features and probabilities are not constructed until the selected configuration is frozen.
    xt=np.asarray([extract_features(records[i]['canonical_url']) for i in tr],dtype=np.float32)
    yt=np.asarray([records[i]['label'] for i in tr]); mt=membership([records[i] for i in tr])
    xv=np.asarray([extract_features(r['canonical_url']) for r in valrows],dtype=np.float32)
    yv=np.asarray([r['label'] for r in valrows]); mv=membership(valrows)
    assert xt.shape[1]==xv.shape[1]==37 and np.all(np.isfinite(xt)) and np.all(np.isfinite(xv))
    scaler=StandardScaler().fit(xt); zt=scaler.transform(xt); zv=scaler.transform(xv)
    candidates=[]; fitted=[]; weighting_audit={}
    for scheme in SCHEMES:
        w=weights(yt,mt,scheme); frac=mt/mt.sum(axis=1,keepdims=True)
        weighting_audit[scheme]={'total_weight':float(w.sum()),'class_totals':{str(k):float(w[yt==k].sum()) for k in (0,1)},
                                 'fractional_source_totals':dict(zip(SOURCES,map(float,(frac*w[:,None]).sum(axis=0))))}
        for c in CS:
            start=time.perf_counter()
            clf=LogisticRegression(C=c,max_iter=3000,tol=1e-7,random_state=42,solver='lbfgs')
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always',ConvergenceWarning); clf.fit(zt,yt,sample_weight=w)
            if any(issubclass(warning.category,ConvergenceWarning) for warning in caught): raise RuntimeError('Estimator failed convergence')
            model=Pipeline([('scaler',scaler),('classifier',clf)])
            raw=clf.predict_proba(zv)[:,1]
            q=np.clip(raw[fit],1e-7,1-1e-7)
            calibration=LogisticRegression(C=1e6,max_iter=2000,tol=1e-9).fit(np.log(q/(1-q))[:,None],yv[fit])
            cal={'method':'sigmoid_on_logit','slope':float(calibration.coef_[0,0]),'intercept':float(calibration.intercept_[0]),'epsilon':1e-7}
            cp=platt_predict(raw,cal)
            fraw,_=frontier(yv[decision],raw[decision],mv[decision]); fcal,_=frontier(yv[decision],cp[decision],mv[decision])
            eraw=evaluate(yv[decision],raw[decision],mv[decision],fraw['diagnostic_recall_frontier_medium'],fraw['diagnostic_high'])
            ecal=evaluate(yv[decision],cp[decision],mv[decision],fcal['diagnostic_recall_frontier_medium'],fcal['diagnostic_high'])
            br=eraw['pooled_at_0_5']['brier_score']; bc=ecal['pooled_at_0_5']['brier_score']
            calibration_checks={
                'positive_slope':cal['slope']>0,'brier_improvement':br-bc>=max(.0001,.01*br),
                'ece_not_worse':ecal['reliability']['ece_10_equal_width']<=eraw['reliability']['ece_10_equal_width'],
                'saturation_allowance':ecal['reliability']['saturation_fraction']<=eraw['reliability']['saturation_fraction']+.01,
                'source_brier_not_worse':all(ecal['per_source'][s]['brier']<=eraw['per_source'][s]['brier']+.001 for s in SOURCES),
                'source_routing_not_worse':all((fcal['source_rates_at_recall_frontier'][s]>=fraw['source_rates_at_recall_frontier'][s]-.001 if j in (0,2) else fcal['source_rates_at_recall_frontier'][s]<=fraw['source_rates_at_recall_frontier'][s]+.001) for j,s in enumerate(SOURCES)),
            }
            adopted=all(calibration_checks.values()); active=cp if adopted else raw; parameters=cal if adopted else None
            frontier_result,curve=frontier(yv[decision],active[decision],mv[decision])
            med,hi=frontier_result['medium'],frontier_result['high']
            passgate=acceptance(yv[decision],active[decision],mv[decision],med,hi) and acceptance(yv,active,mv,med,hi)
            ev=evaluate(yv[decision],active[decision],mv[decision],med,hi)
            entry={'weighting':scheme,'C':c,'calibration_method':'SIGMOID_PLATT' if adopted else 'NONE','calibration_parameters':parameters,
                   'calibration_comparison':{'NONE':eraw,'SIGMOID_PLATT':ecal,'parameters':cal,'checks':calibration_checks,'adopted':adopted},
                   'frontier':frontier_result,'decision_validation':ev,'full_validation':evaluate(yv,active,mv,med,hi),
                   'diagnostic_routing_full_validation':source_metrics(yv,active,mv,frontier_result['diagnostic_recall_frontier_medium'],frontier_result['diagnostic_high']),
                   'development_rate_gate':passgate,'training_seconds':time.perf_counter()-start,'iterations':int(clf.n_iter_[0])}
            candidates.append(entry); fitted.append((model,parameters,active))
            curvepath=REPORT/f'v3_frontier_{scheme.lower()}_{str(c).replace(".","p")}.csv'
            with curvepath.open('w',newline='',encoding='utf-8') as f:
                writer=csv.writer(f); writer.writerow(['threshold',*SOURCES,'pooled_precision'])
                writer.writerows(np.column_stack((curve[0],curve[1],curve[2])))
            print(scheme,c,'gate',passgate,'rates',frontier_result['source_rates_at_recall_frontier'],'Platt',adopted,flush=True)
    dump('v3_weighting_audit.json',weighting_audit)
    def rank(i):
        e=candidates[i]; rates=e['frontier']['source_rates_at_recall_frontier']; ev=e['decision_validation']
        return (not e['development_rate_gate'],not e['frontier']['preferred_proxy_5pct'],max(rates[SOURCES[1]],rates[SOURCES[3]]),
                ev['pooled_at_0_5']['brier_score'],-ev['pooled_at_0_5']['pr_auc'],ev['reliability']['saturation_fraction'],e['C'],SCHEMES.index(e['weighting']))
    chosen=min(range(len(candidates)),key=rank); selected=candidates[chosen]; model,cal,pv=fitted[chosen]
    gate=selected['development_rate_gate']; med=selected['frontier']['medium'] if gate else None; hi=selected['frontier']['high'] if gate else None
    diagnostic_med=selected['frontier']['diagnostic_recall_frontier_medium']; diagnostic_high=selected['frontier']['diagnostic_high']
    inv,fixtures=invariance([records[i] for i in tr],model,cal,med if gate else diagnostic_med,hi if gate else diagnostic_high)
    gate=gate and inv['pass']
    if not gate: med=hi=None
    # Auxiliary classifier is isolated: fixed C, domain-held-out validation partition, no production use.
    primary=np.full(len(valrows),-1); base_sources=np.column_stack((mv[:,:2].any(axis=1),mv[:,2],mv[:,3]))
    unique=base_sources.sum(axis=1)==1; primary[unique]=base_sources[unique].argmax(axis=1)
    af=fit[unique[fit]]; ad=decision[unique[decision]]
    auxiliary=Pipeline([('scaler',StandardScaler()),('classifier',LogisticRegression(C=.1,max_iter=3000,tol=1e-7))])
    auxiliary.fit(xv[af],primary[af]); ap=auxiliary.predict(xv[ad])
    sourceaudit={'diagnostic_only':True,'target_names':['PhiUSIIL','PhishTank','Tranco'], 'fit_count':len(af),'evaluation_count':len(ad),
                 'ambiguous_multi_source_rows_excluded':int((~unique).sum()),'domain_overlap':0,'fixed_C':.1,
                 'accuracy':float(accuracy_score(primary[ad],ap)),'macro_f1':float(f1_score(primary[ad],ap,average='macro')),
                 'confusion_matrix':confusion_matrix(primary[ad],ap).tolist(),
                 'majority_baseline_accuracy':float(max(Counter(primary[ad]).values())/len(ad)),
                 'per_source_feature_distributions':{s:aggregate(xv[mv[:,j]]) for j,s in enumerate(SOURCES)}}
    dump('v3_source_separability.json',sourceaudit); dump('v3_invariance.json',inv)
    frozen={'frozen_at_utc':datetime.now(timezone.utc).isoformat(),'weighting':selected['weighting'],'C':selected['C'],'calibration':cal,
            'calibration_method':selected['calibration_method'],'threshold_medium':med,'threshold_high':hi,
            'diagnostic_threshold_medium':diagnostic_med,'diagnostic_threshold_high':diagnostic_high,
            'diagnostic_thresholds_not_deployment_authorized':not gate,'development_gate':'PASS' if gate else 'HOLD',
            'schema_version':'url-v3','feature_count':37,'model_version':'phishsense-url-v3','android_deployment':'HOLD',
            'source_roles':POLICY['tranco_role'],'selection_policy_sha256':sha(REPORT/'v3_selection_policy.json')}
    artifact=ROOT/'artifacts/phishsense_url_v3.joblib'
    joblib.dump({'model':model,'calibration':cal,'schema_version':'url-v3'},artifact)
    frozen['model_sha256']=sha(artifact)
    (ROOT/'artifacts/feature_schema_v3.json').write_text(json.dumps(feature_schema(),indent=2)+'\n')
    dump('v3_frozen_configuration.json',frozen)
    dump('v3_validation_metrics.json',{'selected_index':chosen,'candidates':candidates,'selected':selected,'frozen':frozen})
    with (REPORT/'v3_model_comparison.csv').open('w',encoding='utf-8',newline='') as f:
        fields=['weighting','C','calibration_method','development_rate_gate','PR_AUC','ROC_AUC','Brier','precision','recall','F1',*SOURCES]
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
        for e in candidates:
            met=e['decision_validation']['pooled_at_0_5']; row={k:e[k] for k in fields[:4]}
            row.update(PR_AUC=met['pr_auc'],ROC_AUC=met['roc_auc'],Brier=met['brier_score'],precision=met['precision'],recall=met['recall'],F1=met['f1'])
            row.update(e['frontier']['source_rates_at_recall_frontier']); writer.writerow(row)
    print('Configuration FROZEN:',frozen['weighting'],frozen['C'],frozen['development_gate'],flush=True)
    lock={'status':'FROZEN_BEFORE_REFERENCE','configuration_sha256':sha(REPORT/'v3_frozen_configuration.json'), 'reference_inference_count':0}
    # Exclusive creation makes a crash conservative: recovery cannot silently rescore reference data.
    with (REPORT/'v3_reference_test_lock.json').open('x',encoding='utf-8') as f: json.dump(lock,f,indent=2)
    testrows=[records[i] for i in te]
    xe=np.asarray([extract_features(r['canonical_url']) for r in testrows],dtype=np.float32)
    ye=np.asarray([r['label'] for r in testrows]); me=membership(testrows)
    lock['status']='REFERENCE_INFERENCE_STARTED'; dump('v3_reference_test_lock.json',lock)
    pe=platt_predict(model.predict_proba(xe)[:,1],cal)  # The only reference inference call.
    reference=evaluate(ye,pe,me,med,hi)
    reference['diagnostic_non_deployment_routing']=source_metrics(ye,pe,me,diagnostic_med,diagnostic_high)
    reference['evaluation_count']=1; dump('v3_internal_reference_metrics.json',reference)
    lock.update(status='COMPLETED_ONCE',reference_inference_count=1,result_sha256=sha(REPORT/'v3_internal_reference_metrics.json'))
    dump('v3_reference_test_lock.json',lock)
    errors={}
    for name,x,y,p,m in [('VALIDATION',xv,yv,pv,mv),('INTERNAL_REFERENCE_TEST',xe,ye,pe,me)]:
        errors[name]={'threshold':med if med is not None else diagnostic_med,
                      'threshold_role':'FROZEN_DEPLOYMENT_CANDIDATE' if gate else 'DIAGNOSTIC_95PCT_RECALL_FRONTIER_NOT_DEPLOYMENT_THRESHOLD', 'per_source':{}}
        t=errors[name]['threshold']
        for j,s in enumerate(SOURCES):
            errors[name]['per_source'][s]={}
            for band,mask in [('LOW',m[:,j]&(p<t)),('ESCALATED',m[:,j]&(p>=t))]:
                errors[name]['per_source'][s][band]={'count':int(mask.sum()),'features':aggregate(x[mask])}
    dump('v3_error_analysis.json',errors)
    onnx_result={'exported':False,'path':None,'maximum_probability_delta':None,'routing_disagreements':None}
    if gate:
        from .pipeline_v2 import export
        import onnx
        import onnxruntime as ort
        graph=export(model,cal)
        onnx.helper.set_model_props(graph,{'model_version':'phishsense-url-v3','schema_version':'url-v3','feature_count':'37'})
        path=ROOT/'artifacts/phishsense_url_v3.onnx'; onnx.save(graph,path)
        session=ort.InferenceSession(str(path),providers=['CPUExecutionProvider'])
        urls=[]; parity_census={}
        for sourcegroup,mask in [('PhiUSIIL',mv[:,:2].any(axis=1)),('PhishTank',mv[:,2]),('Tranco',mv[:,3])]:
            chosen_urls=sorted([r['canonical_url'] for r,keep in zip(valrows,mask) if keep],key=lambda u:hashlib.sha256(u.encode()).hexdigest())[:100]
            assert len(chosen_urls)==100; urls.extend(chosen_urls); parity_census[sourcegroup]=len(chosen_urls)
        urls.extend(fixtures[:100]); parity_census['unlabelled_invariance_fixtures']=100
        xp=np.asarray([extract_features(u) for u in urls],dtype=np.float32)
        py=platt_predict(model.predict_proba(xp)[:,1],cal)
        op=session.run(['phishing_probability'],{'features':xp})[0].astype(float)
        delta=float(np.max(np.abs(op-py)))
        dis=int(np.sum(((py>=med).astype(int)+(py>=hi))!=((op>=med).astype(int)+(op>=hi))))
        onnx_result={'exported':True,'path':str(path.resolve()),'maximum_probability_delta':delta,'routing_disagreements':dis,'sample_census':parity_census,
                     'raw_min':float(op.min()),'raw_max':float(op.max()),'pass':dis==0 and delta<=1e-5}
        if not onnx_result['pass']: frozen['android_deployment']='HOLD_PARITY_FAILED'
    dump('v3_onnx_parity.json',onnx_result)
    frozen['onnx']=onnx_result; frozen['fresh_external_validation_required']=True
    (ROOT/'artifacts/model_metadata_v3.json').write_text(json.dumps(frozen,indent=2)+'\n')
    baseline=json.loads((REPORT/'v3_baseline_preservation_manifest.json').read_text())
    workspace=ROOT.parent
    baseline['after']={p:sha(workspace/p) for p in baseline['before']}
    baseline['all_preserved']=baseline['after']==baseline['before']; assert baseline['all_preserved']
    dump('v3_baseline_preservation_manifest.json',baseline)
    results={'data':census,'split':manifest,'configuration':frozen,'validation':evaluate(yv,pv,mv,med,hi),'source_classifier':sourceaudit,
             'reference':reference,'invariance':inv,'preserved':True,'onnx':onnx_result}
    dump('v3_final_summary.json',results)
    write_reports(results,candidates,errors)
    print('V3 complete; protected hashes unchanged; reference evaluated once.',flush=True)

def block(value):
    return '\n```json\n'+json.dumps(value,indent=2,allow_nan=False)+'\n```\n'

def write_reports(r,candidates,errors):
    cfg=r['configuration']; gate=cfg['development_gate']; selected=r['validation']; ref=r['reference']
    intro=f'# PhishSense URL ML V3\n\n**V3_{gate}**. Android remains HOLD pending fresh external validation.\n\n'
    intro+='All existing V1/V2 artifacts, reports, locks, manifests, data and source files were hashed before the experiment and verified unchanged (70 protected files). Only new V3 files were created.\n\n'
    intro+='PhishTank and Tranco were observed in V1/V2 and now explicitly become DEVELOPMENT TRAINING / VALIDATION DATA. Tranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign. Its existing top100000 domain-root representation is reused; no synthetic labeled URLs, generated paths or new snapshots were added. Full verified-online PhishTank data are eligible; old V1 domain exclusions are not inherited. No URL was opened, resolved or fetched.\n\n'
    intro+='Schema url-v3 reuses frozen V2 normalization and all 37 feature names/order/definitions/vocabulary unchanged. The only schema changes are version and provenance. Unweighted TRAIN scaling is shared across weighting schemes; weighting changes estimator loss only. Source is excluded from inference inputs. Source memberships may overlap but pooled canonical rows are unique.\n\n'
    intro+='Global domain-disjoint splitting uses 128 seed42 allocation trials, optimizing source/row proportions without predictions. Validation calibration-fit and decision domains are disjoint. All candidate/threshold/calibration selection uses decision data; development pass also requires the same frozen pair to pass full validation. Internal reference predictions are produced once after configuration/model hashes are frozen. Existing V1/V2 test files are hashed only and never rescored.\n\n'
    intro+='This experiment changes training source diversity and loss weighting while preserving the feature map. A new split and source composition prevent treating comparisons with V2 as a controlled causal estimate. Popular root proxies cannot represent legitimate deep links. Pooled PR-AUC is average precision; pooled precision/calibration depend on the development mixture and proxy label assumption. Targets are empirical, not population guarantees.\n\n'
    intro+='## Predeclared policy\n'+block(POLICY)+'\n## Data census\n'+block(r['data'])+'\n## Split census and overlap\n'+block(r['split'])
    intro+='\n## Frozen configuration\n'+block(cfg)+'\n## Full validation\n'+block(selected)+'\n## Internal reference evaluated once\n'+block(ref)
    intro+='\n## Invariance and conditional ONNX\n'+block(r['invariance'])+block(r['onnx'])
    if gate=='HOLD':
        intro+='\n## Feature decision\n\n**MULTI_SOURCE_DATA_INSUFFICIENT_OR_FEATURE_SPACE_CONFOUNDED**. Keep the 37-feature research contract. No unsupported deployment threshold pair is forced; escalation fields at deployment thresholds are null. The frozen diagnostic recall-frontier thresholds are research error-analysis points only, explicitly separate from deployment routing. No ONNX is exported.\n'
    else: intro+='\n## Feature decision\n\nDevelopment gates pass: retain the unchanged 37 features. This does not authorize Android deployment.\n'
    intro+='\n## Files\n\nAll 15 candidate per-source distributions, pooled metrics and NONE/Platt reliability comparisons are in v3_validation_metrics.json. Every unique decision threshold is saved in the 15 v3_frontier_*.csv files. v3_model_comparison.csv reports pooled .5 metrics and per-source rates at each candidate recall frontier. Weight totals are in v3_weighting_audit.json. The reference lock and configuration hashes are in v3_reference_test_lock.json and v3_frozen_configuration.json.\n'
    (REPORT/'URL_ML_V3_REPORT.md').write_text(intro,encoding='utf-8')
    robustness='# V3 source robustness\n\nTranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign ground truth. All sources are observed DEVELOPMENT TRAINING / VALIDATION DATA.\n\n'
    robustness+='Auxiliary source Logistic Regression uses validation features only. Its fixed C=.1 classifier is trained on calibration-fit domains and evaluated on disjoint decision domains; ambiguous cross-source rows are excluded. It never enters production, candidate ranking or threshold optimization. High separability is evidence of collection differences, not proof of a particular causal shortcut.\n\n'
    robustness+='## Candidate per-source decision metrics\n\n| Weighting | C | Calibration | Rate gate | Phi phishing recall | Phi benign escalation | PhishTank recall | Tranco proxy escalation |\n|---|---|---|---|---|---|---|---|\n'
    for e in candidates:
        rates=e['frontier']['source_rates_at_recall_frontier']
        robustness+='| '+ ' | '.join(map(str,[e['weighting'],e['C'],e['calibration_method'],e['development_rate_gate'],*[rates[s] for s in SOURCES]]))+' |\n'
    robustness+='\nRates above are candidate diagnostic 95% per-source recall frontier points; a failed gate is not an authorized threshold. See JSON for separate production-supported rates, HIGH alert rates, raw .5 metrics and all score percentiles.\n'
    robustness+='\n## Source classifier and every feature distribution\n'+block(r['source_classifier'])
    robustness+='\n## Selected full-validation routing\n'+block(selected['per_source'])+'\n## Frozen reference routing\n'+block(ref['per_source'])
    (REPORT/'V3_SOURCE_ROBUSTNESS.md').write_text(robustness,encoding='utf-8')
    error='# V3 error analysis\n\nNo URLs browsed, no DNS/WHOIS/HTTP/Gemini/Playwright. Tranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign.\n\n'
    error+='When no deployment pair exists, LOW/ESCALATED below refers only to the frozen diagnostic 95% phishing-source recall frontier. This permits describing the conflicting workloads without manufacturing deployable thresholds. Reference aggregates reuse the single cached prediction vector; no retuning follows.\n\n'
    pattern=['url_length','hostname_length','path_length','subdomain_depth','suspicious_token_count','url_entropy','uses_http_not_https','has_ip_hostname','has_punycode']
    for split,result in errors.items():
        error+='## '+split+'\n\nThreshold role: '+result['threshold_role']+'; value '+str(result['threshold'])+'.\n\n'
        error+='| Source | Band | Count | '+ ' | '.join(pattern)+' |\n|---|---|---|'+'---|'*len(pattern)+'\n'
        for s,bands in result['per_source'].items():
            for band,a in bands.items():
                values=[a['features'][name]['mean'] if a['features'] else None for name in pattern]
                error+='| '+' | '.join(map(str,[s,band,a['count'],*values]))+' |\n'
    error+='\nThe table reports means (binary means are fractions); full percentiles/std/zero fractions for all 37 features are in v3_error_analysis.json. Compare each source LOW and ESCALATED rather than pooling collection differences. Short root URLs with few explicit lexical signals can overlap real phishing; root-only PhiUSIIL benign and Tranco proxies leave legitimate paths/queries unrepresented. Observed associations cannot establish a causal mechanism or verify proxy safety.\n'
    (REPORT/'V3_ERROR_ANALYSIS.md').write_text(error,encoding='utf-8')
    (REPORT/'V3_FRESH_EXTERNAL_VALIDATION_REQUIRED.md').write_text('# Fresh external validation required for V3\n\n**ANDROID DEPLOYMENT HOLD** regardless of development outcome.\n\nPhishTank and Tranco used in V1/V2 and now for V3 fitting/validation are development evidence, not independent external validation. Tranco is POPULAR_DOMAIN_BENIGN_PROXY, not verified benign. Future work requires fresh never-observed sources/snapshots and independently labeled legitimate deep links, with canonical/domain exclusions against the complete V3 development corpus and frozen model/thresholds before evaluation. No fresh data were downloaded in this task.\n',encoding='utf-8')

if __name__=='__main__': main()
