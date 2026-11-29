# V3 error analysis

No URLs browsed, no DNS/WHOIS/HTTP/Gemini/Playwright. Tranco is **POPULAR_DOMAIN_BENIGN_PROXY**, not verified benign.

When no deployment pair exists, LOW/ESCALATED below refers only to the frozen diagnostic 95% phishing-source recall frontier. This permits describing the conflicting workloads without manufacturing deployable thresholds. Reference aggregates reuse the single cached prediction vector; no retuning follows.

## VALIDATION

Threshold role: DIAGNOSTIC_95PCT_RECALL_FRONTIER_NOT_DEPLOYMENT_THRESHOLD; value 0.17645432113162368.

| Source | Band | Count | url_length | hostname_length | path_length | subdomain_depth | suspicious_token_count | url_entropy | uses_http_not_https | has_ip_hostname | has_punycode |
|---|---|---|---|---|---|---|---|---|---|---|---|
| phiusiil_phishing | LOW | 520 | 25.846153846153847 | 17.85576923076923 | 0.0 | 0.6211538461538462 | 0.0 | 3.351498946776757 | 0.009615384615384616 | 0.0 | 0.0057692307692307696 |
| phiusiil_phishing | ESCALATED | 14437 | 48.191036919027496 | 25.64888827318695 | 8.778762900879684 | 1.137493939184041 | 0.06123155780286763 | 3.839115972068738 | 0.5396550529888481 | 0.00768857795940985 | 0.0006926646810279144 |
| phiusiil_benign | LOW | 19525 | 27.016542893725994 | 19.016542893725994 | 0.0 | 1.1473495518565942 | 0.00015364916773367477 | 3.3632924347803015 | 0.0 | 0.0 | 0.0 |
| phiusiil_benign | ESCALATED | 838 | 33.30668257756563 | 25.30668257756563 | 0.0 | 1.5465393794749402 | 0.0059665871121718375 | 3.6948556376527772 | 0.0 | 0.0 | 0.0 |
| phishtank_phishing | LOW | 601 | 27.114808652246257 | 19.03660565723794 | 0.07820299500831947 | 0.6938435940099834 | 0.0016638935108153079 | 3.400980274213134 | 0.0 | 0.0 | 0.03161397670549085 |
| phishtank_phishing | ESCALATED | 10106 | 50.50247377795369 | 26.13516722738967 | 8.649910943993667 | 0.9050069265782703 | 0.05838115970710469 | 4.0532985147145535 | 0.0944983178309915 | 0.00019790223629527012 | 0.0033643380170195925 |
| tranco_benign_proxy | LOW | 13617 | 19.978042153190863 | 11.978042153190865 | 0.0 | 0.07967981199970625 | 0.0002937504589850922 | 3.1145722381237135 | 0.0 | 0.0 | 0.0009546889917015495 |
| tranco_benign_proxy | ESCALATED | 1369 | 26.173119065010958 | 18.173119065010958 | 0.0 | 0.3170197224251278 | 0.008035062089116142 | 3.530009045402354 | 0.0 | 0.0 | 0.005113221329437546 |
## INTERNAL_REFERENCE_TEST

Threshold role: DIAGNOSTIC_95PCT_RECALL_FRONTIER_NOT_DEPLOYMENT_THRESHOLD; value 0.17645432113162368.

| Source | Band | Count | url_length | hostname_length | path_length | subdomain_depth | suspicious_token_count | url_entropy | uses_http_not_https | has_ip_hostname | has_punycode |
|---|---|---|---|---|---|---|---|---|---|---|---|
| phiusiil_phishing | LOW | 377 | 27.106100795755967 | 16.53846153846154 | 2.5543766578249336 | 0.5411140583554377 | 0.007957559681697613 | 3.349993087884918 | 0.0 | 0.0 | 0.0 |
| phiusiil_phishing | ESCALATED | 13911 | 40.99690892099777 | 24.19452232046582 | 4.898785134066566 | 1.2793472791316225 | 0.05750844655308748 | 3.755917235123812 | 0.6442383725109625 | 0.007404212493710013 | 0.0016533678384012653 |
| phiusiil_benign | LOW | 19334 | 26.990638253853316 | 18.990638253853316 | 0.0 | 1.1415123616427019 | 5.172235440157236e-05 | 3.3638779359136604 | 0.0 | 0.0 | 0.0 |
| phiusiil_benign | ESCALATED | 782 | 33.48081841432225 | 25.48081841432225 | 0.0 | 1.5242966751918159 | 0.0076726342710997444 | 3.6782851600281115 | 0.0 | 0.0 | 0.0 |
| phishtank_phishing | LOW | 392 | 24.775510204081634 | 16.59438775510204 | 0.18112244897959184 | 0.5714285714285714 | 0.002551020408163265 | 3.385672003030777 | 0.0 | 0.0 | 0.0 |
| phishtank_phishing | ESCALATED | 11074 | 43.59815784720968 | 18.4211666967672 | 8.693245439768829 | 0.588495575221239 | 0.03494672205165252 | 3.953559175949138 | 0.09246884594545783 | 0.001083619288423334 | 0.00036120642947444465 |
| tranco_benign_proxy | LOW | 13466 | 20.056809743056586 | 12.056809743056586 | 0.0 | 0.07775137383038765 | 0.0004455666122085252 | 3.122225844477644 | 0.0 | 0.0 | 0.0007426110203475419 |
| tranco_benign_proxy | ESCALATED | 1268 | 25.966876971608833 | 17.966876971608833 | 0.0 | 0.36198738170347006 | 0.00946372239747634 | 3.5324890382282366 | 0.0 | 0.0 | 0.00473186119873817 |

The table reports means (binary means are fractions); full percentiles/std/zero fractions for all 37 features are in v3_error_analysis.json. Compare each source LOW and ESCALATED rather than pooling collection differences. Short root URLs with few explicit lexical signals can overlap real phishing; root-only PhiUSIIL benign and Tranco proxies leave legitimate paths/queries unrepresented. Observed associations cannot establish a causal mechanism or verify proxy safety.

## Dominant observed failure pattern

phiusiil_phishing: 520 diagnostic LOW rows versus 14437 escalated. Mean URL length 25.846 versus 48.191; mean path length 0.000 versus 8.779; empty-path fraction 100.000% versus 72.716%; suspicious-token mean 0.000000 versus 0.061232; HTTP fraction 0.962% versus 53.966%. LOW phishing predominantly lacks path/token/HTTP evidence and overlaps the benign root feature region.

phishtank_phishing: 601 diagnostic LOW rows versus 10106 escalated. Mean URL length 27.115 versus 50.502; mean path length 0.078 versus 8.650; empty-path fraction 99.834% versus 68.949%; suspicious-token mean 0.001664 versus 0.058381; HTTP fraction 0.000% versus 9.450%. LOW phishing predominantly lacks path/token/HTTP evidence and overlaps the benign root feature region.

phiusiil_benign: 838 diagnostic escalations. Flagged mean hostname length 25.307 versus LOW 19.017; entropy 3.695 versus 3.363; subdomain depth 1.547 versus 1.147. These are collection-conditioned lexical associations, not verified compromise evidence.

tranco_benign_proxy: 1369 diagnostic escalations. Flagged mean hostname length 18.173 versus LOW 11.978; entropy 3.530 versus 3.115; subdomain depth 0.317 versus 0.080. These are collection-conditioned lexical associations, not verified compromise evidence.

**MULTI_SOURCE_DATA_INSUFFICIENT_OR_FEATURE_SPACE_CONFOUNDED**. Multi-source fitting removes near-universal popular-root alarms but this frozen configuration does not simultaneously satisfy all validation requirements. Keep 37 features; no V4 engineering and no Android/backend change. Fresh labeled legitimate deep-link coverage and independent phishing collections remain evidence gaps.
