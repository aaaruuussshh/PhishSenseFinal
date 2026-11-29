"""Recover the completed investigation under the user's Step 15 gate scope.

No model fitting or threshold selection. Reference access is locked exactly once.
"""
import json
from datetime import datetime, timezone
import joblib
import numpy as np
from . import pipeline_v4 as v


def main():
    r=json.loads((v.REPORT/'v4_validation_metrics.json').read_text())
    config=json.loads((v.REPORT/'v4_frozen_configuration.json').read_text())
    assert not r['reference_touched'] and r['reference'] is None
    assert not (v.REPORT/'v4_reference_test_lock.json').exists()
    original=(v.REPORT/'v4_selection_policy.json').read_bytes()
    with (v.REPORT/'v4_original_policy_before_gate_scope_correction.json').open('xb') as f:
        f.write(original)
    policy=json.loads(original)
    correction={
        'utc':datetime.now(timezone.utc).isoformat(),
        'reason':'User Step 15 explicitly gates HIGH precision on validation decision rows only. The first implementation incorrectly also required full-validation HIGH precision.',
        'change':'Remove only the extra full-validation HIGH gate; retain all four full-validation MEDIUM gates, decision gates, gap and invariance.',
        'no_model_or_feature_or_threshold_changes':True,
        'reference_previously_unopened':True,
        'original_policy_preserved':'v4_original_policy_before_gate_scope_correction.json',
    }
    policy['gate_scope_correction']=correction
    policy['C_selection']='Development gate first (decision HIGH precision and four source gates, plus full-validation four MEDIUM source gates), then full-validation PR-AUC, Brier, smaller C.'
    policy['high']='Decision-only exact lowest precision>=.99 point above MEDIUM with gap>=.01; full-validation HIGH precision is diagnostic only; no retuning.'
    policy['calibration']='Fit only on validation-fit; adopt only if decision Brier improves and decision HIGH/full-and-decision source gates pass.'
    v.POLICY=policy
    v.dump('v4_selection_policy.json',policy)
    for cg in r['C_grid']:
        pd=cg['decision_pair'];fr=cg['full_validation_frontier']
        t=pd['medium']['threshold'] if pd['medium'] else None
        cg['original_extra_full_high_gate_result']=cg['development_pair_gate']
        cg['development_pair_gate']=bool(pd['supported'] and fr['feasible_medium_exists'] and fr['feasible_min_infimum']<t<=fr['feasible_max_inclusive'])
    chosen=min(r['C_grid'],key=lambda c:(not c['development_pair_gate'],-c['pooled_full_validation']['pr_auc'],c['pooled_full_validation']['brier_score'],c['C']))
    assert chosen['C']==config['C']==1.0 and chosen['development_pair_gate']
    assert r['final_validation']['calibration_method']=='NONE'
    assert r['final_validation']['calibration_comparison']['sigmoid_decision_brier']>r['final_validation']['calibration_comparison']['raw_decision_brier']
    assert r['final_invariance']['pass']
    # Reproduce validation probabilities with the already frozen model, never refit.
    bundle=joblib.load(v.ART/'phishsense_url_v4.joblib')
    assert v.sha(v.ART/'phishsense_url_v4.joblib')==config['model_sha256']
    va=v.load_rows('validation.csv');x,y,m=v.arrays(va)
    fit,decision=v.partition(va,[.5,.5],43)
    p=v.calibrate(bundle['model'].predict_proba(x[:,bundle['retained_v3_indices']])[:,1],bundle['calibration'])
    t=config['diagnostic_decision_threshold_medium'];h=config['diagnostic_decision_threshold_high']
    assert v.gate(y[decision],p[decision],m[decision],t,h)
    assert v.gate(y,p,m,t,h,require_high_precision=False)
    full_high=float(y[p>=h].mean());decision_high=float(y[decision][p[decision]>=h].mean())
    correction.update(full_validation_high_precision=full_high,decision_validation_high_precision=decision_high)
    v.dump('v4_gate_scope_correction.json',correction)
    policy['gate_scope_correction']=correction;v.dump('v4_selection_policy.json',policy)
    fv=r['final_validation'];fv['development_gate']=True
    fv['high_precision_full_validation_diagnostic']=full_high
    fv['high_precision_decision_gate']=decision_high
    fv['gate_scope_correction']=correction
    # Sigmoid still rejected on Brier; its original extra-gate result is retained.
    fv['calibration_comparison']['rejection_reason']='Decision Brier worsened; no adoption regardless of gate scope.'
    v.dump('v4_selected_validation_metrics.json',fv)
    config.update(threshold_medium=t,threshold_high=h,development_gate=True,
                  frozen_at_utc=datetime.now(timezone.utc).isoformat(),gate_scope='User Step 15: HIGH precision on decision rows; MEDIUM source gates on decision and full validation')
    v.dump('v4_frozen_configuration.json',config)
    (v.ART/'model_metadata_v4.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    # All features, weights, C, calibration and thresholds are now frozen.
    lock={'status':'FROZEN_BEFORE_REFERENCE','configuration_sha256':v.sha(v.REPORT/'v4_frozen_configuration.json'),
          'model_sha256':config['model_sha256'],'schema_sha256':config['schema_sha256'],'evaluation_count':0}
    with (v.REPORT/'v4_reference_test_lock.json').open('x',encoding='utf-8') as f:json.dump(lock,f,indent=2)
    manifest=json.loads((v.REPORT/'v3_split_manifest.json').read_text())
    refpath=v.ROOT/'data/processed_v3/internal_reference_test.csv'
    assert v.sha(refpath)==manifest['splits']['INTERNAL_REFERENCE_TEST']['sha256']
    test=v.load_rows('internal_reference_test.csv');xe,ye,me=v.arrays(test)
    lock['status']='REFERENCE_INFERENCE_STARTED';v.dump('v4_reference_test_lock.json',lock)
    pe=v.calibrate(bundle['model'].predict_proba(xe[:,bundle['retained_v3_indices']])[:,1],bundle['calibration'])
    ref=v.evaluate(ye,pe,me,t,h)
    ref.update(evaluation_count=1,high_precision=float(ye[pe>=h].mean()),
               frozen_gate_pass=v.gate(ye,pe,me,t,h),configuration_sha256=lock['configuration_sha256'])
    v.dump('v4_internal_reference_metrics.json',ref)
    lock.update(status='COMPLETED_ONCE',evaluation_count=1,result_sha256=v.sha(v.REPORT/'v4_internal_reference_metrics.json'))
    v.dump('v4_reference_test_lock.json',lock)
    assert v.sha(v.REPORT/'v4_frozen_configuration.json')==lock['configuration_sha256']
    assert v.sha(v.ART/'phishsense_url_v4.joblib')==lock['model_sha256']
    assert v.sha(v.ART/'feature_schema_v4.json')==lock['schema_sha256']
    r.update(reference=ref,reference_touched=True,gate_scope_correction=correction,
             verdict='V4_DEVELOPMENT_PASS_FRESH_EXTERNAL_REQUIRED')
    v.dump('v4_validation_metrics.json',r)
    preservation=json.loads((v.REPORT/'v4_preservation_manifest.json').read_text())
    preservation['after']={name:v.sha(v.ROOT/name) for name in preservation['before']}
    preservation['all_preserved']=preservation['after']==preservation['before']
    assert preservation['all_preserved']
    v.dump('v4_preservation_manifest.json',preservation)
    v.write_reports(r)
    report=v.REPORT/'URL_ML_V4_REPORT.md'
    with report.open('a',encoding='utf-8') as f:
        f.write('\n## Gate scope correction before reference access\n'+v.jsonblock(correction))
        f.write('\nThe original implementation added a full-validation HIGH precision gate beyond Step 15. Correcting its scope changed no model, feature, calibration or threshold. The original policy is retained for transparency. Full-validation HIGH precision falls below 99%; decision HIGH precision meets the required gate narrowly. This remains a robustness limitation requiring fresh independent evidence.\n')
        f.write('\nThe selected MEDIUM threshold clears the full-validation feasible lower endpoint by only about 0.000675. The Tranco escalation rate is close to the 10% cap. Development feasibility has been repaired, but population-level margins and legitimate deep-link coverage remain unresolved. Android deployment remains HOLD.\n')
    print(json.dumps({'verdict':r['verdict'],'reference':ref,'preserved':preservation['all_preserved']},indent=2))


if __name__=='__main__':main()
