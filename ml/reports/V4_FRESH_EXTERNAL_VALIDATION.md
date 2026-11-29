# V4 fresh external validation

**INCOMPLETE**; Android remains HOLD.

Official provenance: [OpenPhish Community Feed](https://openphish.com/phishing_feeds.html), [UNB/CIC ISCX-URL2016](https://www.unb.ca/cic/datasets/url-2016.html). The OpenPhish official-domain feed redirects to its own publisher repository, also linked directly by its official feed page; this is the publisher distribution, not a third-party mirror.

OpenPhish is fresh external phishing evidence. ISCX-URL2016 benign URLs are an independent historical benign deep-link benchmark. Historical benign labels do not prove every URL remains benign today. URLs were evaluated only as inert strings. No source was used to tune V4.

## Method and frozen gates

```json
{
  "utc": "2026-10-03T16:05:40.757306+00:00",
  "medium": 0.1629,
  "high": 0.6888,
  "openphish_recall_min": 0.95,
  "iscx_escalation_max": 0.1,
  "iscx_stronger_target": 0.05,
  "iscx_high_concern_above": 0.01,
  "openphish_min_rows": 500,
  "openphish_min_domains": 300,
  "global_development": "Union of all processed V1/V2/V3 TRAIN, VALIDATION and TEST/INTERNAL_REFERENCE_TEST rows; V4 reuses V3. Frozen V4 canonicalization applied to prior canonical URLs.",
  "source_shift_rule": "SEVERE_SHIFT if two-sample KS>=.5 or absolute escalation-rate difference>=.20; MODERATE_SHIFT if KS>=.2 or rate difference>=.05; otherwise NO_MAJOR_SHIFT. Descriptive, never tuning.",
  "network": "Only source downloader requests official dataset endpoints. Evaluation module has no network client. Offline bundled PSL; no evaluated URL requests.",
  "onnx": "Only after complete fresh PASS. No metadata/schema modification on FAIL or incomplete evaluation."
}
```

## Source provenance, census and overlap exclusions

```json
{
  "development": {
    "split_rows": {
      "data\\processed\\test.csv": 35268,
      "data\\processed\\train.csv": 164607,
      "data\\processed\\validation.csv": 35277,
      "data\\processed_v2\\test.csv": 35189,
      "data\\processed_v2\\train.csv": 164293,
      "data\\processed_v2\\validation.csv": 35205,
      "data\\processed_v3\\internal_reference_test.csv": 60348,
      "data\\processed_v3\\train.csv": 285131,
      "data\\processed_v3\\validation.csv": 60688
    },
    "domain_count": 308679,
    "canonical_url_count": 406171,
    "v4_membership": "Exact V3 splits; already included",
    "domain_set_sha256": "1b6e52fc367672f0a0fbf14477f61da75917a062fb03e341bcaf19686295cabe",
    "all_prior_split_files_included": true,
    "prior_reference_read_only_for_overlap_not_model_evaluation": true
  },
  "openphish": {
    "provenance": {
      "requested_url": "https://openphish.com/feed.txt",
      "resolved_url": "https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt",
      "status": 200,
      "download_utc": "2026-10-03T16:03:42.379782+00:00",
      "content_type": "text/plain; charset=utf-8",
      "sha256": "a551da95d0b6972fa672547a0348a9923fcc6f8d6bfe6c3ccf0460f68e2a0b32",
      "bytes": 14221,
      "redirects": [
        {
          "status": 302,
          "url": "https://openphish.com/feed.txt"
        }
      ]
    },
    "census": {
      "raw_rows": 300,
      "valid_rows": 299,
      "invalid_rows": 1,
      "duplicates_removed": 0,
      "exact_canonical_development_overlap": 5,
      "development_domain_overlap_removed": 62,
      "openphish_domain_overlap_removed": 0,
      "final_rows": 237,
      "unique_registered_domains": 208,
      "remaining_development_domain_overlap": 0,
      "remaining_exact_canonical_development_overlap": 0,
      "sample_status": "SAMPLE_LIMITED"
    },
    "routing": {
      "count": 237,
      "LOW": 5,
      "MEDIUM": 8,
      "HIGH": 224,
      "escalation_rate": 0.9789029535864979,
      "high_rate": 0.9451476793248945,
      "score_percentiles": {
        "min": 0.01879962100861766,
        "p01": 0.04222810064154493,
        "p05": 0.577800823930786,
        "p10": 0.8079766882846495,
        "p25": 0.9979299107794565,
        "p50": 0.9999999638468304,
        "p75": 0.9999999999991558,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    }
  },
  "iscx": null
}
```

Exact canonical overlap counts are diagnostic subsets of development-domain exclusions, not additional removal counts. Duplicates are removed first; domain exclusions next. Every external retained row has zero prior-development domain and canonical overlap. No paths or queries are replaced by roots. Registered domains use the frozen offline PSL including private suffixes.

## Error analysis

```json
{
  "openphish": {
    "group_a": "OpenPhish LOW",
    "group_b": "OpenPhish MEDIUM/HIGH",
    "group_a_count": 5,
    "group_b_count": 232,
    "feature_comparisons": [
      {
        "feature": "url_entropy",
        "group_a_mean": 3.2621986865997314,
        "group_b_mean": 4.069580785159407,
        "group_a_median": 3.1219279766082764,
        "group_b_median": 4.11539101600647,
        "signed_smd_a_minus_b": -2.2724769372410414,
        "ks": 0.8491379310344828
      },
      {
        "feature": "url_length",
        "group_a_mean": 22.8,
        "group_b_mean": 45.810344827586206,
        "group_a_median": 21.0,
        "group_b_median": 45.0,
        "signed_smd_a_minus_b": -1.6868878797565496,
        "ks": 0.8275862068965517
      },
      {
        "feature": "hostname_length",
        "group_a_mean": 14.8,
        "group_b_mean": 28.189655172413794,
        "group_a_median": 13.0,
        "group_b_median": 28.0,
        "signed_smd_a_minus_b": -1.5646487385326673,
        "ks": 0.6896551724137931
      },
      {
        "feature": "hostname_entropy",
        "group_a_mean": 3.2621986865997314,
        "group_b_mean": 3.805971693376015,
        "group_a_median": 3.1219279766082764,
        "group_b_median": 3.8527101278305054,
        "signed_smd_a_minus_b": -1.416426779080566,
        "ks": 0.6767241379310345
      },
      {
        "feature": "dot_count",
        "group_a_mean": 1.4,
        "group_b_mean": 2.1077586206896552,
        "group_a_median": 1.0,
        "group_b_median": 2.0,
        "signed_smd_a_minus_b": -1.2705272164723482,
        "ks": 0.47931034482758617
      },
      {
        "feature": "average_token_length",
        "group_a_mean": 3.9166666984558107,
        "group_b_mean": 5.860992298044008,
        "group_a_median": 4.0,
        "group_b_median": 5.4285712242126465,
        "signed_smd_a_minus_b": -1.2580814189797556,
        "ks": 0.7155172413793103
      },
      {
        "feature": "path_to_url_length_ratio",
        "group_a_mean": 0.0,
        "group_b_mean": 0.13567552738020133,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.9586706402089349,
        "ks": 0.3620689655172413
      },
      {
        "feature": "path_slash_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.6982758620689655,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.920722097851285,
        "ks": 0.3620689655172413
      },
      {
        "feature": "uses_http_not_https",
        "group_a_mean": 0.0,
        "group_b_mean": 0.2974137931034483,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.9201226912054531,
        "ks": 0.2974137931034483
      },
      {
        "feature": "path_length",
        "group_a_mean": 0.0,
        "group_b_mean": 7.581896551724138,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.901690026298233,
        "ks": 0.3620689655172413
      },
      {
        "feature": "path_depth",
        "group_a_mean": 0.0,
        "group_b_mean": 0.603448275862069,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.8980265101338745,
        "ks": 0.3620689655172413
      },
      {
        "feature": "max_token_length",
        "group_a_mean": 6.4,
        "group_b_mean": 10.862068965517242,
        "group_a_median": 6.0,
        "group_b_median": 8.0,
        "signed_smd_a_minus_b": -0.8523651980994021,
        "ks": 0.4181034482758621
      },
      {
        "feature": "hyphen_count",
        "group_a_mean": 0.8,
        "group_b_mean": 1.896551724137931,
        "group_a_median": 1.0,
        "group_b_median": 1.0,
        "signed_smd_a_minus_b": -0.7415368077484231,
        "ks": 0.4525862068965517
      },
      {
        "feature": "digit_count",
        "group_a_mean": 1.2,
        "group_b_mean": 4.577586206896552,
        "group_a_median": 0.0,
        "group_b_median": 1.5,
        "signed_smd_a_minus_b": -0.5762831751092798,
        "ks": 0.37327586206896557
      },
      {
        "feature": "special_char_ratio",
        "group_a_mean": 0.1496209070086479,
        "group_b_mean": 0.13226862502252235,
        "group_a_median": 0.1538461595773697,
        "group_b_median": 0.1304347813129425,
        "signed_smd_a_minus_b": 0.4917844153494398,
        "ks": 0.3732758620689655
      },
      {
        "feature": "equals_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.06465517241379311,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.3718182996118766,
        "ks": 0.06465517241379315
      },
      {
        "feature": "question_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.0603448275862069,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.3583857795343965,
        "ks": 0.06034482758620685
      },
      {
        "feature": "repeated_character_run_max",
        "group_a_mean": 2.2,
        "group_b_mean": 1.9137931034482758,
        "group_a_median": 2.0,
        "group_b_median": 2.0,
        "signed_smd_a_minus_b": 0.35701649206565816,
        "ks": 0.19310344827586212
      },
      {
        "feature": "query_parameter_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.06465517241379311,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.3478509291197689,
        "ks": 0.06034482758620685
      },
      {
        "feature": "suspicious_token_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.05603448275862069,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.31950580988313626,
        "ks": 0.051724137931034475
      },
      {
        "feature": "query_to_url_length_ratio",
        "group_a_mean": 0.0,
        "group_b_mean": 0.022268437395064997,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.3114096736307863,
        "ks": 0.06034482758620685
      },
      {
        "feature": "suspicious_token_ratio",
        "group_a_mean": 0.0,
        "group_b_mean": 0.010105364185211987,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.30916124199290373,
        "ks": 0.051724137931034475
      },
      {
        "feature": "query_length",
        "group_a_mean": 0.0,
        "group_b_mean": 2.2758620689655173,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.2845481883309207,
        "ks": 0.06034482758620685
      },
      {
        "feature": "underscore_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.03879310344827586,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.20478359046348596,
        "ks": 0.02155172413793105
      },
      {
        "feature": "digit_ratio",
        "group_a_mean": 0.12000000476837158,
        "group_b_mean": 0.0967993856857306,
        "group_a_median": 0.0,
        "group_b_median": 0.0476190485060215,
        "signed_smd_a_minus_b": 0.12194673107258301,
        "ks": 0.37327586206896557
      },
      {
        "feature": "hostname_to_url_length_ratio",
        "group_a_mean": 0.6334391713142395,
        "group_b_mean": 0.6503829841726813,
        "group_a_median": 0.6190476417541504,
        "group_b_median": 0.7543103396892548,
        "signed_smd_a_minus_b": -0.10677081365138746,
        "ks": 0.5387931034482758
      },
      {
        "feature": "ampersand_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.004310344827586207,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.0930484210398471,
        "ks": 0.004310344827586188
      },
      {
        "feature": "at_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.004310344827586207,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.09304842103984709,
        "ks": 0.004310344827586188
      },
      {
        "feature": "percent_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.03017241379310345,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.09304842103984709,
        "ks": 0.004310344827586188
      },
      {
        "feature": "encoded_character_count",
        "group_a_mean": 0.0,
        "group_b_mean": 0.03017241379310345,
        "group_a_median": 0.0,
        "group_b_median": 0.0,
        "signed_smd_a_minus_b": -0.09304842103984709,
        "ks": 0.004310344827586188
      }
    ]
  },
  "iscx": null
}
```

## Source shift

```json
{
  "openphish_vs_phishtank_validation": {
    "classification": "MODERATE_SHIFT",
    "ks": 0.29209803594714445,
    "escalation_rate_difference": 0.0269089309844619,
    "external": {
      "count": 237,
      "LOW": 5,
      "MEDIUM": 8,
      "HIGH": 224,
      "escalation_rate": 0.9789029535864979,
      "high_rate": 0.9451476793248945,
      "score_percentiles": {
        "min": 0.01879962100861766,
        "p01": 0.04222810064154493,
        "p05": 0.577800823930786,
        "p10": 0.8079766882846495,
        "p25": 0.9979299107794565,
        "p50": 0.9999999638468304,
        "p75": 0.9999999999991558,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "development": {
      "count": 10707,
      "LOW": 514,
      "MEDIUM": 2752,
      "HIGH": 7441,
      "escalation_rate": 0.951994022602036,
      "high_rate": 0.6949659101522369,
      "score_percentiles": {
        "min": 2.6305748464460342e-11,
        "p01": 0.022685289174893854,
        "p05": 0.17376174009813167,
        "p10": 0.34554969697875154,
        "p25": 0.5917078429062195,
        "p50": 0.995104451939291,
        "p75": 0.9999999999446152,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    }
  }
}
```

## Invariance and decision

```json
{
  "invariance": {
    "domain_count": 1000,
    "fixture_count": 4000,
    "canonical_disagreements": 0,
    "feature_disagreements": 0,
    "maximum_probability_delta": 0.0,
    "routing_disagreements": 0,
    "four_transformations": [
      "root_trailing_slash",
      "hostname_case",
      "fragment",
      "default_port"
    ],
    "fixtures_unlabelled_never_training_rows": true,
    "pass": true
  },
  "gates": {
    "openphish": true,
    "iscx_benign": null,
    "zero_development_domain_overlap": true,
    "invariance": true
  },
  "fresh_external_validation": "INCOMPLETE",
  "balanced_external_high_precision_diagnostic": null,
  "strong_5_percent_benign_target": null,
  "high_false_alert_concern": null,
  "frozen_artifacts_unchanged": true,
  "onnx": {
    "export": false,
    "path": null,
    "max_probability_delta": null,
    "routing_disagreements": null
  },
  "blockers": [
    "Official ISCX benign source unavailable: browse.php returns HTTP403 Registration required. Upload original official benign file or supply authorized registration information."
  ]
}
```

## Limitations

Single feed snapshot, domain clusters and historical benign labels limit inference to wider deployment. A small OpenPhish sample is explicitly SAMPLE_LIMITED even if its routing gate passes. No unqualified pooled HIGH precision is reported; the balanced diagnostic assumes equal phishing/benign class weights. Source shift cutoffs are descriptive and declared before inference. No URLs were browsed, resolved or queried. No retraining, normalization/token/feature/threshold changes, backend or Android edits. No repair after seeing results.

## Official All.csv inspection — continuation

The user supplied `ml/data/external/iscx_url2016/All.csv` after official registration. This resolves the earlier download-access blocker. It does **not** supply the raw URL strings required for the benign deep-link evaluation. The complete schema contains 80 precomputed feature/class columns; every non-label cell is numeric or a numeric missing-value representation. `URL_Type_obf_Type` supplies reliable class identities, including the exact benign identity recorded below. No raw URL column exists.

SHA-256: `39bd96b0c4738daf7be9db7fb9561512afa5599ab34484aa5b7e70c1c55034c5`. File bytes and all frozen V4 artifacts remained unchanged. No feature values were used for inference, no non-benign rows were evaluated, and no URL reconstruction was attempted. ISCX inference, deduplication, domain exclusions and subgroup routing were **not run**. Overall fresh validation remains **INCOMPLETE/HOLD**; ONNX was not exported. Obtain the official original benign URL list with preserved paths and queries to continue.

```json
{
  "inspection_utc": "2026-10-04T07:06:01.562536+00:00",
  "file": "C:\\Users\\Aarus\\OneDrive\\Documents\\ChatGPT\\EL sem3\\ml\\data\\external\\iscx_url2016\\All.csv",
  "provenance": "User confirms official UNB/CIC file downloaded directly after registration.",
  "sha256": "39bd96b0c4738daf7be9db7fb9561512afa5599ab34484aa5b7e70c1c55034c5",
  "columns": [
    "Querylength",
    "domain_token_count",
    "path_token_count",
    "avgdomaintokenlen",
    "longdomaintokenlen",
    "avgpathtokenlen",
    "tld",
    "charcompvowels",
    "charcompace",
    "ldl_url",
    "ldl_domain",
    "ldl_path",
    "ldl_filename",
    "ldl_getArg",
    "dld_url",
    "dld_domain",
    "dld_path",
    "dld_filename",
    "dld_getArg",
    "urlLen",
    "domainlength",
    "pathLength",
    "subDirLen",
    "fileNameLen",
    "this.fileExtLen",
    "ArgLen",
    "pathurlRatio",
    "ArgUrlRatio",
    "argDomanRatio",
    "domainUrlRatio",
    "pathDomainRatio",
    "argPathRatio",
    "executable",
    "isPortEighty",
    "NumberofDotsinURL",
    "ISIpAddressInDomainName",
    "CharacterContinuityRate",
    "LongestVariableValue",
    "URL_DigitCount",
    "host_DigitCount",
    "Directory_DigitCount",
    "File_name_DigitCount",
    "Extension_DigitCount",
    "Query_DigitCount",
    "URL_Letter_Count",
    "host_letter_count",
    "Directory_LetterCount",
    "Filename_LetterCount",
    "Extension_LetterCount",
    "Query_LetterCount",
    "LongestPathTokenLength",
    "Domain_LongestWordLength",
    "Path_LongestWordLength",
    "sub-Directory_LongestWordLength",
    "Arguments_LongestWordLength",
    "URL_sensitiveWord",
    "URLQueries_variable",
    "spcharUrl",
    "delimeter_Domain",
    "delimeter_path",
    "delimeter_Count",
    "NumberRate_URL",
    "NumberRate_Domain",
    "NumberRate_DirectoryName",
    "NumberRate_FileName",
    "NumberRate_Extension",
    "NumberRate_AfterPath",
    "SymbolCount_URL",
    "SymbolCount_Domain",
    "SymbolCount_Directoryname",
    "SymbolCount_FileName",
    "SymbolCount_Extension",
    "SymbolCount_Afterpath",
    "Entropy_URL",
    "Entropy_Domain",
    "Entropy_DirectoryName",
    "Entropy_Filename",
    "Entropy_Extension",
    "Entropy_Afterpath",
    "URL_Type_obf_Type"
  ],
  "column_count": 80,
  "total_rows": 36707,
  "malformed_rows": 0,
  "label_column": "URL_Type_obf_Type",
  "label_counts": {
    "Defacement": 7930,
    "benign": 7781,
    "malware": 6712,
    "phishing": 7586,
    "spam": 6698
  },
  "benign_label_present": [
    "benign"
  ],
  "raw_url_column": null,
  "nonnumeric_columns": {
    "URL_Type_obf_Type": {
      "count": 36707,
      "unique_count": 5,
      "values": {
        "Defacement": 7930,
        "benign": 7781,
        "malware": 6712,
        "phishing": 7586,
        "spam": 6698
      }
    }
  },
  "verdict": "CANNOT_SUPPORT_REQUIRED_EXTERNAL_BENIGN_TEST",
  "reason": "All.csv contains precomputed feature columns and class labels, but no raw URL strings. Original URLs, paths, queries and registered domains cannot be recovered reliably from these features.",
  "inference_run": false,
  "benign_labels_only_census": 7781,
  "precomputed_features_used_for_inference": false,
  "source_unchanged": true,
  "frozen_artifacts_unchanged": true
}
```

## Common Crawl replacement benign benchmark

The ISCX All.csv rejection remains recorded. Common Crawl legitimate URLs replace that unavailable raw-URL benchmark for the requested fresh benign gate. The current combined result is **FAIL**; earlier INCOMPLETE status is historical. Full provenance/census/subgroups/errors/shift and unchanged-artifact hashes are in `V4_COMMONCRAWL_EXTERNAL_VALIDATION.md` and `v4_commoncrawl_external_metrics.json`.

```json
{
  "provenance": {
    "dataset_title": "Phishing URL dataset",
    "contributor": "Tandin Wangchuk",
    "doi": "10.17632/3jddhy2f6s.1",
    "official_record": "https://data.mendeley.com/datasets/3jddhy2f6s/1",
    "role": "FRESH_EXTERNAL_BENIGN_COMMONCRAWL",
    "legitimate_source": "Common Crawl CC-MAIN-2024-33",
    "filename": "data\\external\\commoncrawl_benign\\dataset2.csv",
    "sha256": "fccce1a99282b3cd8a1fe08fa83350fe44f7afc4c8889a6d0a94ef9c4d7897e3",
    "file_size": 11234312,
    "raw_columns": [
      "URL",
      "Label"
    ],
    "raw_total_rows": 149726,
    "url_column": "URL",
    "label_column": "Label",
    "label_values": {
      "1": 54807,
      "0": 94919
    },
    "legitimate_label_used": "0",
    "label_semantics_evidence": "Unique exact match between original record class census (94,919 legitimate / 54,807 phishing) and local label census (0=94,919 / 1=54,807). Mapping is dataset-specific, not assumed from numeric encoding.",
    "download_timestamp": "Not supplied; filesystem timestamp is not asserted as download time.",
    "inspection_utc": "2026-10-04T07:15:36.564402+00:00",
    "phishing_subset_used": false,
    "dataset_engineered_features_used": false
  },
  "census": {
    "raw_rows": 94919,
    "valid_rows": 94908,
    "invalid_rows": 11,
    "duplicates_removed": 20513,
    "development_domain_overlap_removed": 69931,
    "openphish_domain_overlap_removed": 0,
    "final_rows": 4464,
    "unique_registered_domains": 405,
    "remaining_development_domain_overlap": 0,
    "exact_canonical_overlap_policy": "Necessarily excluded by registered-domain overlap; no redundant pre-exclusion count computed in this continuation."
  },
  "routing": {
    "count": 4464,
    "LOW": 0,
    "MEDIUM": 4,
    "HIGH": 4460,
    "escalation_rate": 1.0,
    "high_rate": 0.9991039426523297,
    "score_percentiles": {
      "min": 0.17453081629315673,
      "p01": 0.9964809211132193,
      "p05": 0.9999999665845206,
      "p10": 0.9999999979118255,
      "p25": 0.99999999999994,
      "p50": 1.0,
      "p75": 1.0,
      "p90": 1.0,
      "p95": 1.0,
      "p99": 1.0,
      "max": 1.0
    }
  },
  "subgroups": {
    "HAS_PATH": {
      "count": 4278,
      "LOW": 0,
      "MEDIUM": 0,
      "HIGH": 4278,
      "escalation_rate": 1.0,
      "high_rate": 1.0,
      "score_percentiles": {
        "min": 0.9999872257413766,
        "p01": 0.9999997567078712,
        "p05": 0.9999999906316616,
        "p10": 0.9999999990306264,
        "p25": 0.9999999999999722,
        "p50": 1.0,
        "p75": 1.0,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "HAS_QUERY": {
      "count": 491,
      "LOW": 0,
      "MEDIUM": 0,
      "HIGH": 491,
      "escalation_rate": 1.0,
      "high_rate": 1.0,
      "score_percentiles": {
        "min": 0.9999999060867769,
        "p01": 0.9999999901375581,
        "p05": 1.0,
        "p10": 1.0,
        "p25": 1.0,
        "p50": 1.0,
        "p75": 1.0,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "HAS_PATH_AND_QUERY": {
      "count": 435,
      "LOW": 0,
      "MEDIUM": 0,
      "HIGH": 435,
      "escalation_rate": 1.0,
      "high_rate": 1.0,
      "score_percentiles": {
        "min": 0.9999999060867769,
        "p01": 1.0,
        "p05": 1.0,
        "p10": 1.0,
        "p25": 1.0,
        "p50": 1.0,
        "p75": 1.0,
        "p90": 1.0,
        "p95": 1.0,
        "p99": 1.0,
        "max": 1.0
      }
    },
    "ROOT_LIKE": {
      "count": 130,
      "LOW": 0,
      "MEDIUM": 4,
      "HIGH": 126,
      "escalation_rate": 1.0,
      "high_rate": 0.9692307692307692,
      "score_percentiles": {
        "min": 0.17453081629315673,
        "p01": 0.4229346431163978,
        "p05": 0.8321294460718682,
        "p10": 0.9074536315993819,
        "p25": 0.9820953475785097,
        "p50": 0.9999928123405671,
        "p75": 0.999999998375106,
        "p90": 0.9999999999976104,
        "p95": 0.9999999999996737,
        "p99": 0.9999999999999858,
        "max": 0.9999999999999993
      }
    }
  },
  "gates": {
    "benign": false,
    "openphish": true,
    "zero_development_domain_overlap": true,
    "zero_openphish_domain_overlap": true,
    "invariance": true
  },
  "invariance": {
    "domain_count": 1000,
    "fixture_count": 4000,
    "canonical_disagreements": 0,
    "feature_disagreements": 0,
    "maximum_probability_delta": 0.0,
    "routing_disagreements": 0,
    "four_transformations": [
      "root_trailing_slash",
      "hostname_case",
      "fragment",
      "default_port"
    ],
    "fixtures_unlabelled_never_training_rows": true,
    "pass": true
  },
  "fresh_external_validation": "FAIL",
  "onnx": {
    "export": false,
    "path": null,
    "maximum_probability_delta": null,
    "routing_disagreements": null
  }
}
```

## Final decision and benign error aggregates

**V4_FRESH_EXTERNAL_FAIL_ANDROID_HOLD**. The frozen 10% benign escalation gate failed: 100% of retained legitimate URLs escalated, and 99.9104% entered HIGH. ONNX export is prohibited by the failed gate. No model or threshold repair was attempted.

No benign LOW URLs remain, so escalated-vs-LOW feature differences are not estimable. The following existing-feature aggregates describe the errors without fabricating a comparison. Domains are clustered and the benchmark is SAMPLE_LIMITED (4,464 rows, 405 domains).

```json
[
  {
    "feature": "url_length",
    "count": 4464,
    "mean": 73.9910394265233,
    "min": 21.0,
    "p10": 41.0,
    "median": 61.5,
    "p90": 116.0,
    "max": 672.0
  },
  {
    "feature": "hostname_length",
    "count": 4464,
    "mean": 27.136200716845877,
    "min": 14.0,
    "p10": 18.0,
    "median": 26.0,
    "p90": 39.0,
    "max": 70.0
  },
  {
    "feature": "path_length",
    "count": 4464,
    "mean": 30.018145161290324,
    "min": 0.0,
    "p10": 11.0,
    "median": 24.0,
    "p90": 60.0,
    "max": 242.0
  },
  {
    "feature": "query_length",
    "count": 4464,
    "mean": 8.872087813620071,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 6.0,
    "max": 570.0
  },
  {
    "feature": "dot_count",
    "count": 4464,
    "mean": 2.953181003584229,
    "min": 1.0,
    "p10": 2.0,
    "median": 3.0,
    "p90": 5.0,
    "max": 15.0
  },
  {
    "feature": "hyphen_count",
    "count": 4464,
    "mean": 1.9861111111111112,
    "min": 0.0,
    "p10": 0.0,
    "median": 1.0,
    "p90": 5.0,
    "max": 29.0
  },
  {
    "feature": "underscore_count",
    "count": 4464,
    "mean": 0.23364695340501793,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 17.0
  },
  {
    "feature": "path_slash_count",
    "count": 4464,
    "mean": 2.7004928315412187,
    "min": 0.0,
    "p10": 1.0,
    "median": 2.0,
    "p90": 5.0,
    "max": 15.0
  },
  {
    "feature": "digit_count",
    "count": 4464,
    "mean": 9.229166666666666,
    "min": 0.0,
    "p10": 0.0,
    "median": 8.0,
    "p90": 18.0,
    "max": 94.0
  },
  {
    "feature": "at_count",
    "count": 4464,
    "mean": 0.0013440860215053765,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 2.0
  },
  {
    "feature": "question_count",
    "count": 4464,
    "mean": 0.11491935483870967,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 3.0
  },
  {
    "feature": "equals_count",
    "count": 4464,
    "mean": 0.4464605734767025,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 20.0
  },
  {
    "feature": "ampersand_count",
    "count": 4464,
    "mean": 0.3288530465949821,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 18.0
  },
  {
    "feature": "percent_count",
    "count": 4464,
    "mean": 0.4390681003584229,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 66.0
  },
  {
    "feature": "digit_ratio",
    "count": 4464,
    "mean": 0.15215031498680925,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.12922201305627823,
    "p90": 0.32692307233810425,
    "max": 0.5
  },
  {
    "feature": "special_char_ratio",
    "count": 4464,
    "mean": 0.1371672802152426,
    "min": 0.05000000074505806,
    "p10": 0.09090909361839294,
    "median": 0.13636364042758942,
    "p90": 0.17499999701976776,
    "max": 0.3076923191547394
  },
  {
    "feature": "path_depth",
    "count": 4464,
    "mean": 2.5403225806451615,
    "min": 0.0,
    "p10": 1.0,
    "median": 2.0,
    "p90": 5.0,
    "max": 15.0
  },
  {
    "feature": "query_parameter_count",
    "count": 4464,
    "mean": 0.4388440860215054,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 19.0
  },
  {
    "feature": "url_entropy",
    "count": 4464,
    "mean": 4.385854852883192,
    "min": 3.2037017345428467,
    "p10": 3.969777798652649,
    "median": 4.409495830535889,
    "p90": 4.7543579101562505,
    "max": 5.706936836242676
  },
  {
    "feature": "hostname_entropy",
    "count": 4464,
    "mean": 3.8393718658489138,
    "min": 2.8556036949157715,
    "p10": 3.419381856918335,
    "median": 3.8230679035186768,
    "p90": 4.253434181213379,
    "max": 4.82181978225708
  },
  {
    "feature": "max_token_length",
    "count": 4464,
    "mean": 13.053091397849462,
    "min": 6.0,
    "p10": 8.0,
    "median": 11.0,
    "p90": 20.0,
    "max": 54.0
  },
  {
    "feature": "average_token_length",
    "count": 4464,
    "mean": 5.9703567025375195,
    "min": 2.232142925262451,
    "p10": 4.449999809265137,
    "median": 5.625,
    "p90": 8.199999809265137,
    "max": 12.666666984558105
  },
  {
    "feature": "uses_http_not_https",
    "count": 4464,
    "mean": 0.24596774193548387,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 1.0,
    "max": 1.0
  },
  {
    "feature": "suspicious_token_count",
    "count": 4464,
    "mean": 0.01568100358422939,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 2.0
  },
  {
    "feature": "suspicious_token_ratio",
    "count": 4464,
    "mean": 0.0016675169225431657,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 0.2857142984867096
  },
  {
    "feature": "repeated_character_run_max",
    "count": 4464,
    "mean": 2.0454749103942653,
    "min": 1.0,
    "p10": 1.0,
    "median": 2.0,
    "p90": 3.0,
    "max": 8.0
  },
  {
    "feature": "encoded_character_count",
    "count": 4464,
    "mean": 0.4390681003584229,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.0,
    "max": 66.0
  },
  {
    "feature": "hostname_to_url_length_ratio",
    "count": 4464,
    "mean": 0.42511814500215234,
    "min": 0.05239180102944374,
    "p10": 0.2481940194964409,
    "median": 0.4000000059604645,
    "p90": 0.6134164333343508,
    "max": 0.8870967626571655
  },
  {
    "feature": "path_to_url_length_ratio",
    "count": 4464,
    "mean": 0.3968260662878887,
    "min": 0.0,
    "p10": 0.16363635659217834,
    "median": 0.41259920597076416,
    "p90": 0.630877995491028,
    "max": 0.8673835396766663
  },
  {
    "feature": "query_to_url_length_ratio",
    "count": 4464,
    "mean": 0.048307887824272276,
    "min": 0.0,
    "p10": 0.0,
    "median": 0.0,
    "p90": 0.10696930736303487,
    "max": 0.8724373579025269
  }
]
```
