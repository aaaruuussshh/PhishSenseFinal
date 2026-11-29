"""Post-run documentation/consistency audit. Never fits or scores reference data."""
import csv
import json
from pathlib import Path
import joblib
import numpy as np
from .features_v3 import extract_features
from .pipeline_v3 import SOURCES, partition, membership, sha, evaluate, platt_predict, dump

ROOT=Path(__file__).resolve().parents[1]
REPORT=ROOT/'reports'

def main():
    final=json.loads((REPORT/'v3_final_summary.json').read_text())
    lock=json.loads((REPORT/'v3_reference_test_lock.json').read_text())
    assert lock['status']=='COMPLETED_ONCE' and lock['reference_inference_count']==1
    assert lock['configuration_sha256']==sha(REPORT/'v3_frozen_configuration.json')
    assert lock['result_sha256']==sha(REPORT/'v3_internal_reference_metrics.json')
    model_path=ROOT/'artifacts/phishsense_url_v3.joblib'
    assert sha(model_path)==final['configuration']['model_sha256']
    # VALIDATION ONLY. Boundaries stay frozen; this adds pooled diagnostic band metrics.
    with (ROOT/'data/processed_v3/validation.csv').open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    for r in rows: r['label']=int(r['label'])
    fit,decision=partition(rows,[.5,.5],43)
    fit_domains={rows[i]['registered_domain'] for i in fit}
    decision_domains={rows[i]['registered_domain'] for i in decision}
    assert len(fit_domains&decision_domains)==0
    details={name:{'count':len(indices),'domains':len({rows[i]['registered_domain'] for i in indices}),
                   'source_census':dict(zip(SOURCES,map(int,membership([rows[i] for i in indices]).sum(axis=0))))}
             for name,indices in [('calibration_fit',fit),('decision',decision)]}
    dump('v3_validation_role_manifest.json',{'roles':details,'domain_overlap':0,'seed':43})
    saved=joblib.load(model_path)
    x=np.asarray([extract_features(r['canonical_url']) for r in rows],dtype=np.float32)
    y=np.asarray([r['label'] for r in rows]); m=membership(rows)
    p=platt_predict(saved['model'].predict_proba(x)[:,1],saved['calibration'])
    cfg=final['configuration']; t=cfg['diagnostic_threshold_medium']; h=cfg['diagnostic_threshold_high']
    diagnostic=evaluate(y,p,m,t,h)
    from .evaluation import metrics
    diagnostic['pooled_medium_operating_point']=metrics(y,p,t)
    diagnostic['pooled_high_operating_point']=metrics(y,p,h) if h is not None else None
    diagnostic['role']='FROZEN_DIAGNOSTIC_ONLY; neither threshold adopted for deployment; no threshold search or reference scoring in this audit'
    diagnostic['unique_row_bands']={name:{'count':int(mask.sum()),'phishing':int(y[mask].sum()),'benign_or_proxy':int(np.sum(y[mask]==0))}
                                  for name,mask in [('LOW',p<t),('MEDIUM',(p>=t)&(p<h)),('HIGH',p>=h)]} if h is not None else None
    dump('v3_frozen_diagnostic_validation_metrics.json',diagnostic)
    # A score cache makes additional documentation independent of further inference.
    roles=np.full(len(rows),'calibration_fit',dtype=object); roles[decision]='decision'
    with (REPORT/'v3_selected_validation_scores.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['canonical_url_sha256','label','source','validation_role','probability'])
        import hashlib
        for r,role,score in zip(rows,roles,p):
            w.writerow([hashlib.sha256(r['canonical_url'].encode()).hexdigest(),r['label'],r['source'],role,float(score)])
    rates=diagnostic['per_source']
    highprecision=diagnostic['pooled_high_operating_point']['precision'] if h is not None else None
    constraints={'phiusiil_phishing_recall':rates[SOURCES[0]]['escalation_rate']>=.95,
                 'phishtank_phishing_recall':rates[SOURCES[2]]['escalation_rate']>=.95,
                 'phiusiil_benign_escalation':rates[SOURCES[1]]['escalation_rate']<=.10,
                 'tranco_proxy_escalation':rates[SOURCES[3]]['escalation_rate']<=.10,
                 'high_precision':highprecision is not None and highprecision>=.99,
                 'threshold_gap':h is not None and h-t>=.01,
                 'domain_overlap':not any(final['split']['overlap'].values()),
                 'invariance':final['invariance']['pass']}
    dump('v3_development_gate_breakdown.json',{'frozen_diagnostic_validation_constraints':constraints,
          'decision_medium':t,'decision_high':h,'full_validation_high_precision':highprecision,
          'selected_deployment_medium':cfg['threshold_medium'],'selected_deployment_high':cfg['threshold_high']})
    summary='\n## Frozen diagnostic interpretation\n\n'
    summary+=f'The selected SOURCE_STRATUM_BALANCED C=0.3 model retains NONE calibration. The decision frontier at MEDIUM {t:.17g} and HIGH {h:.17g} is a **diagnostic pair only**; deployment thresholds remain null. Full validation PhishTank recall is {rates[SOURCES[2]]["escalation_rate"]:.10%}, below 95%, and HIGH pooled precision is {highprecision:.10%}. Full-validation PhiUSIIL phishing recall is {rates[SOURCES[0]]["escalation_rate"]:.10%}, PhiUSIIL benign escalation {rates[SOURCES[1]]["escalation_rate"]:.10%}, Tranco proxy escalation {rates[SOURCES[3]]["escalation_rate"]:.10%}, and proxy HIGH {rates[SOURCES[3]]["high_alert_rate"]:.10%}. Tranco remains POPULAR_DOMAIN_BENIGN_PROXY, not verified benign.\n\n'
    summary+='All 15 tested candidates failed the predeclared decision-selection plus full-validation confirmation procedure. This is a failure of this experiment; it is not a proof that every imaginable validation threshold/calibration method is impossible. The complete searched **decision** frontiers are archived; no alternative configuration or boundary was selected after reference results. The only additional inference in this documentation audit uses VALIDATION at already frozen diagnostic thresholds.\n\n'
    summary+=f'Source-classification accuracy is {final["source_classifier"]["accuracy"]:.10%}, macro-F1 {final["source_classifier"]["macro_f1"]:.10f}, versus majority accuracy {final["source_classifier"]["majority_baseline_accuracy"]:.10%}. This held-domain diagnostic indicates persistent source distinguishability; it does not prove the phishing model used a specific shortcut. The validation subrole census is in v3_validation_role_manifest.json. Nine contract regressions pass (v3_contract_regression.json), and 4,000 representation fixtures across 1,000 TRAIN roots show zero disagreements and zero probability delta.\n'
    for name in ['URL_ML_V3_REPORT.md','V3_SOURCE_ROBUSTNESS.md']:
        with (REPORT/name).open('a',encoding='utf-8') as f: f.write(summary)
    errors=json.loads((REPORT/'v3_error_analysis.json').read_text())['VALIDATION']['per_source']
    paragraph='\n## Dominant observed failure pattern\n\n'
    for s in [SOURCES[0],SOURCES[2]]:
        low=errors[s]['LOW']; escalated=errors[s]['ESCALATED']; a=low['features']; b=escalated['features']
        paragraph+=f'{s}: {low["count"]} diagnostic LOW rows versus {escalated["count"]} escalated. Mean URL length {a["url_length"]["mean"]:.3f} versus {b["url_length"]["mean"]:.3f}; mean path length {a["path_length"]["mean"]:.3f} versus {b["path_length"]["mean"]:.3f}; empty-path fraction {a["path_length"]["zero_fraction"]:.3%} versus {b["path_length"]["zero_fraction"]:.3%}; suspicious-token mean {a["suspicious_token_count"]["mean"]:.6f} versus {b["suspicious_token_count"]["mean"]:.6f}; HTTP fraction {a["uses_http_not_https"]["mean"]:.3%} versus {b["uses_http_not_https"]["mean"]:.3%}. LOW phishing predominantly lacks path/token/HTTP evidence and overlaps the benign root feature region.\n\n'
    for s in [SOURCES[1],SOURCES[3]]:
        low=errors[s]['LOW']; escalated=errors[s]['ESCALATED']; a=low['features']; b=escalated['features']
        paragraph+=f'{s}: {escalated["count"]} diagnostic escalations. Flagged mean hostname length {b["hostname_length"]["mean"]:.3f} versus LOW {a["hostname_length"]["mean"]:.3f}; entropy {b["url_entropy"]["mean"]:.3f} versus {a["url_entropy"]["mean"]:.3f}; subdomain depth {b["subdomain_depth"]["mean"]:.3f} versus {a["subdomain_depth"]["mean"]:.3f}. These are collection-conditioned lexical associations, not verified compromise evidence.\n\n'
    paragraph+='**MULTI_SOURCE_DATA_INSUFFICIENT_OR_FEATURE_SPACE_CONFOUNDED**. Multi-source fitting removes near-universal popular-root alarms but this frozen configuration does not simultaneously satisfy all validation requirements. Keep 37 features; no V4 engineering and no Android/backend change. Fresh labeled legitimate deep-link coverage and independent phishing collections remain evidence gaps.\n'
    with (REPORT/'V3_ERROR_ANALYSIS.md').open('a',encoding='utf-8') as f: f.write(paragraph)
    baseline=json.loads((REPORT/'v3_baseline_preservation_manifest.json').read_text())
    assert all(sha(ROOT.parent/p)==h for p,h in baseline['before'].items())
    print(json.dumps({'constraints':constraints,'full_validation_high_precision':highprecision,'diagnostic_bands':diagnostic['unique_row_bands'],'protected_files':len(baseline['before']),'reference_count':lock['reference_inference_count']},indent=2))

if __name__=='__main__': main()
