"""Write evidence-based diagnostic conclusions; no inference or training."""
import json
from . import pipeline_v4 as v


def main():
    path=v.REPORT/'v4_fresh_benign_failure_audit.json';r=json.loads(path.read_text())
    n=r['coverage']['POOLED_UNIQUE_BENIGN_TRAIN']['count']
    r['root_cause']={
        'primary':'LEGITIMATE_DEEP_LINK_UNDERREPRESENTATION',
        'secondary':['PATH_QUERY_COMPLEXITY_CONFOUNDED_WITH_PHISHING','SOURCE_SPECIFIC_LEXICAL_SIGNAL','LENGTH_ENTROPY_SOURCE_SHIFT'],
        'not_supported_as_primary':'SUSPICIOUS_TOKEN_FALSE_SIGNAL',
        'evidence':{
            'training_benign_path_query_counts':'0 paths and 0 queries among 163,621 unique benign TRAIN rows; both source strata have zero.',
            'commoncrawl_path_query_counts':'4,278 paths; 491 queries; 435 path+query out of 4,464.',
            'path_ratio_mean_log_odds_contribution':12.337404527645514,
            'digit_count_mean_log_odds_contribution':9.023945805263033,
            'path_depth_mean_log_odds_contribution':7.811458298719691,
            'path_slash_count_mean_log_odds_contribution':7.546506256152187,
            'median_total_logit':43.64326800608443,
            'root_like_high':'126/130 (96.9231%): missing deep-link coverage does not alone explain every error.',
            'root_like_shift':'Common Crawl root-like median hostname length 27.5 and digit count 3; all-root TRAIN benign pooled p99 digit_count=3. Source/host lexical extrapolation is associated with errors as well.',
            'length_shift':'Common Crawl mean URL length 73.991 vs Phi benign 27.275 / Tranco proxy 20.544; mean URL-length logit contribution +5.278.',
            'entropy_qualification':'Entropy is strongly shifted (SMD 3.122 / 3.638), but mean entropy contributions total only +0.268. ENTROPY neutralization retains 99.9104% HIGH. Thus entropy is a shift marker, not a leading logit driver.',
            'counterfactuals':'Best single path-ratio neutralization retains 98.6783% HIGH; best requested group LENGTH retains 94.7357% HIGH. Multiple correlated signals accumulate; no isolated feature explains/repairs the failure.',
            'token_qualification':'Only 68/4464 URLs contain a frozen suspicious token; 4396 with none also escalate. Vocabulary is not the primary failure mechanism.',
            'ood':'4187/4464 (93.7948%) exceed training-benign central ranges on at least 6 features; 29 have no such univariate OOD flags but still escalate.',
        },
        'causal_limit':'Observed associations and frozen linear sensitivities support coverage/confounding diagnoses; median replacements are generally off the valid URL manifold and do not establish independent causal effects.'}
    r['v5_data_requirements']={
        'build_v5_now':False,'features_apparently_usable':'PLAUSIBLE_NOT_ESTABLISHED; no evidence requiring a new model family. Validate after representative real data, without declaring the current features sufficient.',
        'fundamentally_unsafe_features':'No URL-only feature is shown intrinsically unusable. Structure/length/digit/HTTP/vocabulary presence are not standalone phishing evidence. Current learned effects are unsafe for deployment.',
        'flagged_for_review':['path_to_url_length_ratio','digit_count','path_depth','path_slash_count','url_length','hostname_length','path_length','query_length','query_to_url_length_ratio','query_parameter_count','uses_http_not_https','repeated_character_run_max','url_entropy','hostname_entropy'],
        'underrepresented_structures':['All nonempty legitimate paths and queries','Path lengths 1-10,11-30,31-60,61-120,>120','Path depth 1,2,3-4,>=5','Query lengths 1-20,21-50,51-100,>100; repeated/multiple parameters','Legitimate IDs/digits, encoded paths/queries, long article/document/product/search/authentication links','HTTP and HTTPS legitimate sites; roots without www; varied subdomains/host lengths'],
        'approximate_additional_real_deep_link_rows':{'minimum_planning_goal_25_percent_benign_mix':round(n/3),'50_percent_mix_goal':n,
            'formula':'If all existing N root-like benign rows remain, D/(N+D)=target, so D=N*target/(1-target). Approximately 55k–165k additional genuine benign deep links for 25–50% coverage. Planning targets, not statistically proven sample requirements or guarantees.'},
        'approximate_domains':'>=10,000 additional registered domains; cap per-domain concentration; not thousands of duplicates from a few hosts.',
        'sources':'>=3 independently collected/curated legitimate deep-link sources; multiple collection windows and web categories; preserve raw URLs and verify label provenance.',
        'query_coverage_planning_goal':'Ensure >=10k real query-bearing URLs spanning all query-length/path+query buckets, nested within broader collection. Target >=10% query-bearing coverage in final benign TRAIN; plan source/structure quotas before evaluation.',
        'protocol':'Observed Common Crawl may support a separately authorized future development task but is no longer untouched external validation. Reserve new domain-disjoint, temporally/source-independent evaluation before any V5 selection. Keep class/source attribution and domain overlap auditing; do not convert legitimate paths to roots.',
        'multi_source_legitimate_deep_link_training_required':True,
        'current_task_changes':'None; V4 remains frozen failed external. No data was trained on.'}
    v.dump('v4_fresh_benign_failure_audit.json',r)
    report=v.REPORT/'V4_FRESH_BENIGN_FAILURE_AUDIT.md'
    with report.open('a',encoding='utf-8') as f:
        f.write('\n## Root-cause decision\n\nPrimary: **LEGITIMATE_DEEP_LINK_UNDERREPRESENTATION**. Both development benign sources contain zero paths and queries in TRAIN, so these source/collection conventions coincide with the benign label. The deployed linear decision treats multiple ordinary deep-link features as strong phishing evidence. Mean path-ratio contribution is +12.337 log-odds, digit count +9.024, depth +7.811, and path slashes +7.547; median total logit is 43.643. Sigmoid saturation explains the near-one scores.\n\n')
        f.write('This is broader than one token or one feature. Removing one frozen contribution is insufficient, and the requested LENGTH group still leaves 94.736% HIGH. Root-like Common Crawl rows also fail (126/130 HIGH), so benign source/host lexical coverage is a second limitation. Length/entropy distributions shift sharply, but entropy contributes only about +0.268 log-odds on average and is not a leading driver. Suspicious-token matches affect 68 rows, not the 4,396 token-free errors.\n'+v.jsonblock(r['root_cause']))
        f.write('\n## V5 data requirements — no V5 built\n'+v.jsonblock(r['v5_data_requirements']))
        f.write('\nThe data quantities are planning heuristics tied to explicit mixture fractions, not promises that those counts will pass gates. The existing 30-feature space may remain useful after coverage repair, but this audit cannot establish that without a separately authorized training/evaluation task. No feature removal, vocabulary change or alternative model family is prescribed.\n')
    assert all(v.sha(v.ROOT/name)==digest for name,digest in r['preservation']['before'].items())
    print('Root-cause and V5 data requirements documented; historical artifacts unchanged.')


if __name__=='__main__':main()
