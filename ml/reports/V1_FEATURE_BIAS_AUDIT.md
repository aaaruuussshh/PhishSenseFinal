# V1 feature bias audit

## Frozen model coefficient census

standardized inputs from train-fitted StandardScaler; not raw per-unit coefficients

Positive coefficients:

| Feature | Coefficient | Absolute rank |
| --- | --- | --- |
| slash_count | 15.968666932387402 | 1 |
| uses_http_not_https | 8.225092459749181 | 2 |
| average_token_length | 7.437254525343713 | 4 |
| hostname_digit_count | 6.0571550324535 | 6 |
| query_length | 4.456114961766395 | 7 |
| path_to_url_length_ratio | 3.152074900754366 | 8 |
| url_length | 2.9322121673050487 | 9 |
| digit_count | 2.5256136436229206 | 11 |
| hostname_hyphen_count | 2.5194947031954826 | 12 |
| hyphen_count | 1.2158100555968205 | 15 |
| query_to_url_length_ratio | 1.0296401597388647 | 17 |
| dot_count | 0.9566197263507347 | 18 |
| subdomain_depth | 0.9279400983610893 | 19 |
| hostname_dot_count | 0.8593259629480764 | 20 |
| question_count | 0.7877039988648011 | 21 |

Negative coefficients: only 11 exist; no positive coefficients are relabeled to fill 15 slots.

| Feature | Coefficient | Absolute rank |
| --- | --- | --- |
| hostname_to_url_length_ratio | -7.76806068906213 | 3 |
| max_token_length | -6.8502949311209 | 5 |
| digit_ratio | -2.544696697125923 | 10 |
| repeated_character_run_max | -1.382496148976381 | 13 |
| special_char_ratio | -1.2564516629937055 | 14 |
| hostname_length | -1.1288001200288664 | 16 |
| url_entropy | -0.6587160064088418 | 23 |
| has_ip_hostname | -0.4335524386206148 | 27 |
| colon_count | -0.29874097770249564 | 32 |
| underscore_count | -0.177090972978619 | 35 |
| has_explicit_port | -0.09809894703686957 | 37 |

## Source feature distributions

TRAIN+VALIDATION only; original test not used for feature-distribution decisions
External rows are the original cleaned, domain-excluded snapshots used for V1. Tranco is a popular-domain proxy, not verified benign.

```json
{
  "PhiUSIIL_benign": {
    "slash_count": {
      "count": 114704,
      "mean": 2.0,
      "std": 0.0,
      "min": 2.0,
      "p25": 2.0,
      "p50": 2.0,
      "p75": 2.0,
      "p95": 2.0,
      "max": 2.0,
      "zero_fraction": 0.0
    },
    "colon_count": {
      "count": 114704,
      "mean": 1.0,
      "std": 0.0,
      "min": 1.0,
      "p25": 1.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 1.0,
      "max": 1.0,
      "zero_fraction": 0.0
    },
    "url_length": {
      "count": 114704,
      "mean": 27.23701876133352,
      "std": 4.809960085596875,
      "min": 16.0,
      "p25": 24.0,
      "p50": 27.0,
      "p75": 30.0,
      "p95": 36.0,
      "max": 56.0,
      "zero_fraction": 0.0
    },
    "path_length": {
      "count": 114704,
      "mean": 0.0,
      "std": 0.0,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 0.0,
      "max": 0.0,
      "zero_fraction": 1.0
    },
    "path_depth": {
      "count": 114704,
      "mean": 0.0,
      "std": 0.0,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 0.0,
      "max": 0.0,
      "zero_fraction": 1.0
    },
    "query_length": {
      "count": 114704,
      "mean": 0.0,
      "std": 0.0,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 0.0,
      "max": 0.0,
      "zero_fraction": 1.0
    },
    "suspicious_token_count": {
      "count": 114704,
      "mean": 0.0003312874877946715,
      "std": 0.018198289381013318,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 0.0,
      "max": 1.0,
      "zero_fraction": 0.9996687125122053
    },
    "uses_http_not_https": {
      "count": 114704,
      "mean": 0.0,
      "std": 0.0,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 0.0,
      "max": 0.0,
      "zero_fraction": 1.0
    },
    "hostname_length": {
      "count": 114704,
      "mean": 19.23701876133352,
      "std": 4.809960085596875,
      "min": 8.0,
      "p25": 16.0,
      "p50": 19.0,
      "p75": 22.0,
      "p95": 28.0,
      "max": 48.0,
      "zero_fraction": 0.0
    },
    "subdomain_depth": {
      "count": 114704,
      "mean": 1.1596631329334635,
      "std": 0.4004061591278855,
      "min": 1.0,
      "p25": 1.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 2.0,
      "max": 4.0,
      "zero_fraction": 0.0
    }
  },
  "PhiUSIIL_phishing": {
    "slash_count": {
      "count": 85180,
      "mean": 3.0109415355717304,
      "std": 1.3322617506544845,
      "min": 2.0,
      "p25": 2.0,
      "p50": 3.0,
      "p75": 3.0,
      "p95": 5.0,
      "max": 68.0,
      "zero_fraction": 0.0
    },
    "colon_count": {
      "count": 85180,
      "mean": 1.0108123972763559,
      "std": 0.16212958874525862,
      "min": 1.0,
      "p25": 1.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 1.0,
      "max": 17.0,
      "zero_fraction": 0.0
    },
    "url_length": {
      "count": 85180,
      "mean": 45.73093449166471,
      "std": 51.77948782185717,
      "min": 14.0,
      "p25": 26.0,
      "p50": 34.0,
      "p75": 48.0,
      "p95": 98.0,
      "max": 4247.0,
      "zero_fraction": 0.0
    },
    "path_length": {
      "count": 85180,
      "mean": 8.596231509744072,
      "std": 31.464506886231955,
      "min": 0.0,
      "p25": 0.0,
      "p50": 1.0,
      "p75": 6.0,
      "p95": 52.0,
      "max": 4211.0,
      "zero_fraction": 0.39511622446583705
    },
    "path_depth": {
      "count": 85180,
      "mean": 0.578621742193003,
      "std": 1.2025764301496242,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 1.0,
      "p95": 3.0,
      "max": 27.0,
      "zero_fraction": 0.7285160835876966
    },
    "query_length": {
      "count": 85180,
      "mean": 5.057278703921108,
      "std": 37.27215820347558,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 12.0,
      "max": 3391.0,
      "zero_fraction": 0.938412772951397
    },
    "suspicious_token_count": {
      "count": 85180,
      "mean": 0.05868748532519371,
      "std": 0.2808688524738309,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 1.0,
      "max": 8.0,
      "zero_fraction": 0.9497652030993191
    },
    "uses_http_not_https": {
      "count": 85180,
      "mean": 0.505670345151444,
      "std": 0.4999678461519936,
      "min": 0.0,
      "p25": 0.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 1.0,
      "max": 1.0,
      "zero_fraction": 0.494329654848556
    },
    "hostname_length": {
      "count": 85180,
      "mean": 24.517656726931204,
      "std": 12.277806103216449,
      "min": 4.0,
      "p25": 16.0,
      "p50": 22.0,
      "p75": 29.0,
      "p95": 47.0,
      "max": 105.0,
      "zero_fraction": 0.0
    },
    "subdomain_depth": {
      "count": 85180,
      "mean": 1.144576191594271,
      "std": 0.7750250448544475,
      "min": 0.0,
      "p25": 1.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 2.0,
      "max": 10.0,
      "zero_fraction": 0.14204038506691713
    }
  },
  "PhishTank_phishing": {
    "slash_count": {
      "count": 41312,
      "mean": 3.2092854376452364,
      "std": 1.0926808081158255,
      "min": 2.0,
      "p25": 3.0,
      "p50": 3.0,
      "p75": 3.0,
      "p95": 5.0,
      "max": 104.0,
      "zero_fraction": 0.0
    },
    "colon_count": {
      "count": 41312,
      "mean": 1.0068987219209915,
      "std": 0.1047194187704227,
      "min": 1.0,
      "p25": 1.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 1.0,
      "max": 7.0,
      "zero_fraction": 0.0
    },
    "url_length": {
      "count": 41312,
      "mean": 50.311870642912474,
      "std": 58.914947972176066,
      "min": 12.0,
      "p25": 30.0,
      "p50": 40.0,
      "p75": 50.0,
      "p95": 99.0,
      "max": 3654.0,
      "zero_fraction": 0.0
    },
    "path_length": {
      "count": 41312,
      "mean": 8.702919248644461,
      "std": 18.577457417213125,
      "min": 0.0,
      "p25": 1.0,
      "p50": 4.0,
      "p75": 10.0,
      "p95": 33.0,
      "max": 997.0,
      "zero_fraction": 0.11650367931835787
    },
    "path_depth": {
      "count": 41312,
      "mean": 0.7635795894655306,
      "std": 1.044445604656423,
      "min": 0.0,
      "p25": 0.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 3.0,
      "max": 28.0,
      "zero_fraction": 0.48615414407436097
    },
    "query_length": {
      "count": 41312,
      "mean": 8.273431448489543,
      "std": 53.235751148887495,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 41.0,
      "max": 3624.0,
      "zero_fraction": 0.9053785824941906
    },
    "suspicious_token_count": {
      "count": 41312,
      "mean": 0.056036986831913244,
      "std": 0.254950708672742,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 1.0,
      "max": 4.0,
      "zero_fraction": 0.9493609604957397
    },
    "uses_http_not_https": {
      "count": 41312,
      "mean": 0.14293667699457785,
      "std": 0.3500082618515249,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 1.0,
      "max": 1.0,
      "zero_fraction": 0.8570633230054222
    },
    "hostname_length": {
      "count": 41312,
      "mean": 25.362073973663826,
      "std": 13.42323696091438,
      "min": 4.0,
      "p25": 16.0,
      "p50": 24.0,
      "p75": 33.0,
      "p95": 45.0,
      "max": 109.0,
      "zero_fraction": 0.0
    },
    "subdomain_depth": {
      "count": 41312,
      "mean": 0.8373596049573974,
      "std": 0.5247140415222031,
      "min": 0.0,
      "p25": 1.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 2.0,
      "max": 7.0,
      "zero_fraction": 0.22238090627420604
    }
  },
  "Tranco_proxy": {
    "slash_count": {
      "count": 88153,
      "mean": 3.0,
      "std": 0.0,
      "min": 3.0,
      "p25": 3.0,
      "p50": 3.0,
      "p75": 3.0,
      "p95": 3.0,
      "max": 3.0,
      "zero_fraction": 0.0
    },
    "colon_count": {
      "count": 88153,
      "mean": 1.0,
      "std": 0.0,
      "min": 1.0,
      "p25": 1.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 1.0,
      "max": 1.0,
      "zero_fraction": 0.0
    },
    "url_length": {
      "count": 88153,
      "mean": 21.593955962928092,
      "std": 3.8389115138316354,
      "min": 13.0,
      "p25": 19.0,
      "p50": 21.0,
      "p75": 24.0,
      "p95": 29.0,
      "max": 75.0,
      "zero_fraction": 0.0
    },
    "path_length": {
      "count": 88153,
      "mean": 1.0,
      "std": 0.0,
      "min": 1.0,
      "p25": 1.0,
      "p50": 1.0,
      "p75": 1.0,
      "p95": 1.0,
      "max": 1.0,
      "zero_fraction": 0.0
    },
    "path_depth": {
      "count": 88153,
      "mean": 0.0,
      "std": 0.0,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 0.0,
      "max": 0.0,
      "zero_fraction": 1.0
    },
    "query_length": {
      "count": 88153,
      "mean": 0.0,
      "std": 0.0,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 0.0,
      "max": 0.0,
      "zero_fraction": 1.0
    },
    "suspicious_token_count": {
      "count": 88153,
      "mean": 0.0011570791691717808,
      "std": 0.0343282414902738,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 0.0,
      "max": 2.0,
      "zero_fraction": 0.9988542647442514
    },
    "uses_http_not_https": {
      "count": 88153,
      "mean": 0.0,
      "std": 0.0,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 0.0,
      "max": 0.0,
      "zero_fraction": 1.0
    },
    "hostname_length": {
      "count": 88153,
      "mean": 12.59395596292809,
      "std": 3.8389115138316354,
      "min": 4.0,
      "p25": 10.0,
      "p50": 12.0,
      "p75": 15.0,
      "p95": 20.0,
      "max": 66.0,
      "zero_fraction": 0.0
    },
    "subdomain_depth": {
      "count": 88153,
      "mean": 0.09486914795866278,
      "std": 0.2976814064947411,
      "min": 0.0,
      "p25": 0.0,
      "p50": 0.0,
      "p75": 0.0,
      "p95": 1.0,
      "max": 2.0,
      "zero_fraction": 0.9065034655655508
    }
  }
}
```

## Severe-shift flags

Flagging rule fixed for this descriptive audit: absolute pooled standardized mean difference >=1, or a change from a constant development feature. This is not a statistical/causal guarantee.

```json
[
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "slash_count",
    "absolute_standardized_mean_difference": null,
    "development_constant_shift": true,
    "severe_shift": true
  },
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "colon_count",
    "absolute_standardized_mean_difference": null,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "url_length",
    "absolute_standardized_mean_difference": 1.2967769133109979,
    "development_constant_shift": false,
    "severe_shift": true
  },
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "path_length",
    "absolute_standardized_mean_difference": null,
    "development_constant_shift": true,
    "severe_shift": true
  },
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "path_depth",
    "absolute_standardized_mean_difference": null,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "query_length",
    "absolute_standardized_mean_difference": null,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "suspicious_token_count",
    "absolute_standardized_mean_difference": 0.030057559067564923,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "uses_http_not_https",
    "absolute_standardized_mean_difference": null,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "hostname_length",
    "absolute_standardized_mean_difference": 1.5265771050929204,
    "development_constant_shift": false,
    "severe_shift": true
  },
  {
    "comparison": "PhiUSIIL_benign vs Tranco_proxy",
    "feature": "subdomain_depth",
    "absolute_standardized_mean_difference": 3.01810152279148,
    "development_constant_shift": false,
    "severe_shift": true
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "slash_count",
    "absolute_standardized_mean_difference": 0.16279387512586727,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "colon_count",
    "absolute_standardized_mean_difference": 0.028676362670873565,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "url_length",
    "absolute_standardized_mean_difference": 0.08259581094804115,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "path_length",
    "absolute_standardized_mean_difference": 0.004129206229974321,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "path_depth",
    "absolute_standardized_mean_difference": 0.16421872424915337,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "query_length",
    "absolute_standardized_mean_difference": 0.06998868074858904,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "suspicious_token_count",
    "absolute_standardized_mean_difference": 0.009881696583691263,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "uses_http_not_https",
    "absolute_standardized_mean_difference": 0.8405336399545478,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "hostname_length",
    "absolute_standardized_mean_difference": 0.06564557519577757,
    "development_constant_shift": false,
    "severe_shift": false
  },
  {
    "comparison": "PhiUSIIL_phishing vs PhishTank_phishing",
    "feature": "subdomain_depth",
    "absolute_standardized_mean_difference": 0.4642056466306174,
    "development_constant_shift": false,
    "severe_shift": false
  }
]
```

## Interpretation

Whole-URL slash_count has the largest absolute standardized coefficient (15.97). All development benign URLs have an empty path and two scheme slashes, while prescribed Tranco roots have a slash path and three whole-URL slashes.
HTTP usage also has a large coefficient and class/source imbalance; hostname ratios, token lengths and digit features carry additional source associations.
colon_count includes the scheme colon, which is constant syntax; explicit port and IP indicators already represent much of its meaningful authority signal. V2 removes this dedicated feature.
The audit does not prove a single-feature cause. Canonical root/default-port equivalence and component syntax definitions are repaired in V2; remaining collection/class artifacts must be tested honestly.
No V1 artifact, original test score, model weight or threshold is changed.
