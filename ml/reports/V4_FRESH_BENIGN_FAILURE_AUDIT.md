# Frozen V4 fresh benign failure audit

**FROZEN_FAILED_EXTERNAL**. Diagnostic analysis of already observed Common Crawl legitimate evidence. No training, tuning, ONNX, Android/backend edits or historical-report overwrites.

## Reproduction

```json
{
  "failure_reproduced": true,
  "prediction_max_delta": 0.0,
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
  "intercept": 8.616812473887073,
  "logit_distribution": {
    "mean": 50.18711428498269,
    "p10": 19.986977313596608,
    "p25": 30.443908329730096,
    "median": 43.64326800608443,
    "p75": 66.09006257403297,
    "p90": 81.99227141291595,
    "p99": 169.5283813146052
  },
  "logit_reconstruction_max_delta": 1.7053025658242404e-13
}
```

## Benign feature distributions, all 30 features

```json
{
  "PhiUSIIL_BENIGN_VALIDATION": {
    "url_length": {
      "mean": 27.27540146343859,
      "p10": 21.0,
      "p25": 24.0,
      "median": 27.0,
      "p75": 30.0,
      "p90": 34.0,
      "p99": 40.0
    },
    "hostname_length": {
      "mean": 19.27540146343859,
      "p10": 13.0,
      "p25": 16.0,
      "median": 19.0,
      "p75": 22.0,
      "p90": 26.0,
      "p99": 32.0
    },
    "path_length": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "query_length": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "dot_count": {
      "mean": 2.163777439473555,
      "p10": 2.0,
      "p25": 2.0,
      "median": 2.0,
      "p75": 2.0,
      "p90": 3.0,
      "p99": 4.0
    },
    "hyphen_count": {
      "mean": 0.08431959927319158,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 1.0
    },
    "underscore_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "path_slash_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "digit_count": {
      "mean": 0.05382311054363306,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 2.0
    },
    "at_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "question_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "equals_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "ampersand_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "percent_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "digit_ratio": {
      "mean": 0.003229014425558741,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.13333334028720856
    },
    "special_char_ratio": {
      "mean": 0.12312569589956579,
      "p10": 0.07999999821186066,
      "p25": 0.095238097012043,
      "median": 0.11764705926179886,
      "p75": 0.1428571492433548,
      "p90": 0.1764705926179886,
      "p99": 0.2222222238779068
    },
    "path_depth": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "query_parameter_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "url_entropy": {
      "mean": 3.3769372790570356,
      "p10": 2.950212001800537,
      "p25": 3.1820058822631836,
      "median": 3.4273335933685303,
      "p75": 3.605388641357422,
      "p90": 3.7622673511505127,
      "p99": 3.9582290649414062
    },
    "hostname_entropy": {
      "mean": 3.3769372790570356,
      "p10": 2.950212001800537,
      "p25": 3.1820058822631836,
      "median": 3.4273335933685303,
      "p75": 3.605388641357422,
      "p90": 3.7622673511505127,
      "p99": 3.9582290649414062
    },
    "max_token_length": {
      "mean": 10.481215930854981,
      "p10": 5.0,
      "p25": 7.0,
      "median": 10.0,
      "p75": 13.0,
      "p90": 17.0,
      "p99": 23.0
    },
    "average_token_length": {
      "mean": 5.332807403606463,
      "p10": 3.3333332538604736,
      "p25": 4.0,
      "median": 5.25,
      "p75": 6.333333492279053,
      "p90": 7.666666507720947,
      "p99": 9.666666984558105
    },
    "uses_http_not_https": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "suspicious_token_count": {
      "mean": 0.0003928694200265187,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "suspicious_token_ratio": {
      "mean": 0.00010558365838839007,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "repeated_character_run_max": {
      "mean": 3.000049108677503,
      "p10": 3.0,
      "p25": 3.0,
      "median": 3.0,
      "p75": 3.0,
      "p90": 3.0,
      "p99": 3.0
    },
    "encoded_character_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "hostname_to_url_length_ratio": {
      "mean": 0.6974543738808923,
      "p10": 0.6190476417541504,
      "p25": 0.6666666865348816,
      "median": 0.7037037014961243,
      "p75": 0.7333333492279053,
      "p90": 0.7647058963775635,
      "p99": 0.800000011920929
    },
    "path_to_url_length_ratio": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "query_to_url_length_ratio": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    }
  },
  "TRANCO_PROXY_VALIDATION": {
    "url_length": {
      "mean": 20.543974376084346,
      "p10": 16.0,
      "p25": 18.0,
      "median": 20.0,
      "p75": 23.0,
      "p90": 26.0,
      "p99": 32.0
    },
    "hostname_length": {
      "mean": 12.543974376084345,
      "p10": 8.0,
      "p25": 10.0,
      "median": 12.0,
      "p75": 15.0,
      "p90": 18.0,
      "p99": 24.0
    },
    "path_length": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "query_length": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "dot_count": {
      "mean": 1.1013612705191511,
      "p10": 1.0,
      "p25": 1.0,
      "median": 1.0,
      "p75": 1.0,
      "p90": 1.5,
      "p99": 2.0
    },
    "hyphen_count": {
      "mean": 0.09422127318830908,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 1.0
    },
    "underscore_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "path_slash_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "digit_count": {
      "mean": 0.1760976911784332,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 3.0
    },
    "at_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "question_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "equals_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "ampersand_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "percent_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "digit_ratio": {
      "mean": 0.015343688502231603,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.3333333432674408
    },
    "special_char_ratio": {
      "mean": 0.10183513939818652,
      "p10": 0.0625,
      "p25": 0.0714285746216774,
      "median": 0.09090909361839294,
      "p75": 0.125,
      "p90": 0.1666666716337204,
      "p99": 0.2222222238779068
    },
    "path_depth": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "query_parameter_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "url_entropy": {
      "mean": 3.1525231916246117,
      "p10": 2.721928119659424,
      "p25": 2.9219281673431396,
      "median": 3.1820058822631836,
      "p75": 3.392747402191162,
      "p90": 3.572469472885132,
      "p99": 3.8365917205810547
    },
    "hostname_entropy": {
      "mean": 3.1525231916246117,
      "p10": 2.721928119659424,
      "p25": 2.9219281673431396,
      "median": 3.1820058822631836,
      "p75": 3.392747402191162,
      "p90": 3.572469472885132,
      "p99": 3.8365917205810547
    },
    "max_token_length": {
      "mean": 8.05872147337515,
      "p10": 4.0,
      "p25": 6.0,
      "median": 8.0,
      "p75": 10.0,
      "p90": 13.0,
      "p99": 19.0
    },
    "average_token_length": {
      "mean": 5.287470530034957,
      "p10": 3.0,
      "p25": 4.0,
      "median": 5.0,
      "p75": 6.5,
      "p90": 7.5,
      "p99": 10.5
    },
    "uses_http_not_https": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "suspicious_token_count": {
      "mean": 0.001000934205258241,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "suspicious_token_ratio": {
      "mean": 0.00036144846831306064,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "repeated_character_run_max": {
      "mean": 1.2067930068063526,
      "p10": 1.0,
      "p25": 1.0,
      "median": 1.0,
      "p75": 1.0,
      "p90": 2.0,
      "p99": 2.0
    },
    "encoded_character_count": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "hostname_to_url_length_ratio": {
      "mean": 0.5973153967720063,
      "p10": 0.5,
      "p25": 0.5555555820465088,
      "median": 0.6000000238418579,
      "p75": 0.6521739363670349,
      "p90": 0.692307710647583,
      "p99": 0.75
    },
    "path_to_url_length_ratio": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "query_to_url_length_ratio": {
      "mean": 0.0,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    }
  },
  "COMMONCRAWL_BENIGN": {
    "url_length": {
      "mean": 73.9910394265233,
      "p10": 41.0,
      "p25": 49.0,
      "median": 61.5,
      "p75": 83.0,
      "p90": 116.0,
      "p99": 302.3699999999999
    },
    "hostname_length": {
      "mean": 27.136200716845877,
      "p10": 18.0,
      "p25": 22.0,
      "median": 26.0,
      "p75": 30.0,
      "p90": 39.0,
      "p99": 54.0
    },
    "path_length": {
      "mean": 30.018145161290324,
      "p10": 11.0,
      "p25": 15.0,
      "median": 24.0,
      "p75": 38.0,
      "p90": 60.0,
      "p99": 110.0
    },
    "query_length": {
      "mean": 8.872087813620071,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 6.0,
      "p99": 246.0
    },
    "dot_count": {
      "mean": 2.953181003584229,
      "p10": 2.0,
      "p25": 2.0,
      "median": 3.0,
      "p75": 3.0,
      "p90": 5.0,
      "p99": 7.0
    },
    "hyphen_count": {
      "mean": 1.9861111111111112,
      "p10": 0.0,
      "p25": 0.0,
      "median": 1.0,
      "p75": 3.0,
      "p90": 5.0,
      "p99": 14.0
    },
    "underscore_count": {
      "mean": 0.23364695340501793,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 1.0,
      "p99": 3.0
    },
    "path_slash_count": {
      "mean": 2.7004928315412187,
      "p10": 1.0,
      "p25": 1.0,
      "median": 2.0,
      "p75": 4.0,
      "p90": 5.0,
      "p99": 7.0
    },
    "digit_count": {
      "mean": 9.229166666666666,
      "p10": 0.0,
      "p25": 3.0,
      "median": 8.0,
      "p75": 14.0,
      "p90": 18.0,
      "p99": 38.0
    },
    "at_count": {
      "mean": 0.0013440860215053765,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0
    },
    "question_count": {
      "mean": 0.11491935483870967,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 1.0,
      "p99": 1.0
    },
    "equals_count": {
      "mean": 0.4464605734767025,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 1.0,
      "p99": 17.0
    },
    "ampersand_count": {
      "mean": 0.3288530465949821,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 16.0
    },
    "percent_count": {
      "mean": 0.4390681003584229,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 12.0
    },
    "digit_ratio": {
      "mean": 0.15215031498680925,
      "p10": 0.0,
      "p25": 0.04958677664399147,
      "median": 0.12922201305627823,
      "p75": 0.2571428716182709,
      "p90": 0.32692307233810425,
      "p99": 0.3928571343421936
    },
    "special_char_ratio": {
      "mean": 0.1371672802152426,
      "p10": 0.09090909361839294,
      "p25": 0.11799444444477558,
      "median": 0.13636364042758942,
      "p75": 0.1565704084932804,
      "p90": 0.17499999701976776,
      "p99": 0.23076923191547394
    },
    "path_depth": {
      "mean": 2.5403225806451615,
      "p10": 1.0,
      "p25": 1.0,
      "median": 2.0,
      "p75": 4.0,
      "p90": 5.0,
      "p99": 7.0
    },
    "query_parameter_count": {
      "mean": 0.4388440860215054,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 1.0,
      "p99": 17.0
    },
    "url_entropy": {
      "mean": 4.385854852883192,
      "p10": 3.969777798652649,
      "p25": 4.171979546546936,
      "median": 4.409495830535889,
      "p75": 4.576608180999756,
      "p90": 4.7543579101562505,
      "p99": 5.49178759098053
    },
    "hostname_entropy": {
      "mean": 3.8393718658489138,
      "p10": 3.419381856918335,
      "p25": 3.672905683517456,
      "median": 3.8230679035186768,
      "p75": 4.002458214759827,
      "p90": 4.253434181213379,
      "p99": 4.431623458862305
    },
    "max_token_length": {
      "mean": 13.053091397849462,
      "p10": 8.0,
      "p25": 9.0,
      "median": 11.0,
      "p75": 14.0,
      "p90": 20.0,
      "p99": 39.0
    },
    "average_token_length": {
      "mean": 5.9703567025375195,
      "p10": 4.449999809265137,
      "p25": 4.875,
      "median": 5.625,
      "p75": 6.599999904632568,
      "p90": 8.199999809265137,
      "p99": 10.399999618530273
    },
    "uses_http_not_https": {
      "mean": 0.24596774193548387,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 1.0,
      "p99": 1.0
    },
    "suspicious_token_count": {
      "mean": 0.01568100358422939,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 1.0
    },
    "suspicious_token_ratio": {
      "mean": 0.0016675169225431657,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 0.0714285746216774
    },
    "repeated_character_run_max": {
      "mean": 2.0454749103942653,
      "p10": 1.0,
      "p25": 2.0,
      "median": 2.0,
      "p75": 2.0,
      "p90": 3.0,
      "p99": 5.369999999999891
    },
    "encoded_character_count": {
      "mean": 0.4390681003584229,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.0,
      "p99": 12.0
    },
    "hostname_to_url_length_ratio": {
      "mean": 0.42511814500215234,
      "p10": 0.2481940194964409,
      "p25": 0.3257773816585541,
      "median": 0.4000000059604645,
      "p75": 0.5270270109176636,
      "p90": 0.6134164333343508,
      "p99": 0.7966101765632629
    },
    "path_to_url_length_ratio": {
      "mean": 0.3968260662878887,
      "p10": 0.16363635659217834,
      "p25": 0.2777777910232544,
      "median": 0.41259920597076416,
      "p75": 0.515625,
      "p90": 0.630877995491028,
      "p99": 0.7660860770940779
    },
    "query_to_url_length_ratio": {
      "mean": 0.048307887824272276,
      "p10": 0.0,
      "p25": 0.0,
      "median": 0.0,
      "p75": 0.0,
      "p90": 0.10696930736303487,
      "p99": 0.8133974182605741
    }
  }
}
```

## Feature shifts

```json
{
  "rank_rule": "Descending maximum KS vs either validation-benign source, then maximum abs SMD, then schema order. Wasserstein is in original feature units, not comparable across features. SMD uses pooled population SD.",
  "rank": [
    "url_length",
    "path_to_url_length_ratio",
    "path_slash_count",
    "path_depth",
    "path_length",
    "url_entropy",
    "dot_count",
    "hostname_length",
    "hostname_to_url_length_ratio",
    "repeated_character_run_max",
    "digit_ratio",
    "digit_count",
    "hostname_entropy",
    "special_char_ratio",
    "max_token_length",
    "hyphen_count",
    "average_token_length",
    "uses_http_not_https",
    "underscore_count",
    "equals_count",
    "question_count",
    "query_to_url_length_ratio",
    "query_length",
    "query_parameter_count",
    "ampersand_count",
    "percent_count",
    "encoded_character_count",
    "suspicious_token_count",
    "suspicious_token_ratio",
    "at_count"
  ],
  "shifts": [
    {
      "feature": "url_length",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 73.9910394265233,
      "development_mean": 27.27540146343859,
      "signed_smd_commoncrawl_minus_development": 1.4272870248382612,
      "smd_constant_case": null,
      "ks": 0.9142735647284932,
      "wasserstein": 46.71563796308471
    },
    {
      "feature": "hostname_length",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 27.136200716845877,
      "development_mean": 19.27540146343859,
      "signed_smd_commoncrawl_minus_development": 1.1684413606361894,
      "smd_constant_case": null,
      "ks": 0.46838846706471093,
      "wasserstein": 7.860799253407289
    },
    {
      "feature": "path_length",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 30.018145161290324,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 1.873226979007101,
      "smd_constant_case": null,
      "ks": 0.9583333333333334,
      "wasserstein": 30.018145161290324
    },
    {
      "feature": "query_length",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 8.872087813620071,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.3140387974877243,
      "smd_constant_case": null,
      "ks": 0.10999103942652333,
      "wasserstein": 8.87208781362007
    },
    {
      "feature": "dot_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 2.953181003584229,
      "development_mean": 2.163777439473555,
      "signed_smd_commoncrawl_minus_development": 0.8698610767307232,
      "smd_constant_case": null,
      "ks": 0.4282522111666093,
      "wasserstein": 0.7902996214583446
    },
    {
      "feature": "hyphen_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 1.9861111111111112,
      "development_mean": 0.08431959927319158,
      "signed_smd_commoncrawl_minus_development": 0.8880998460216406,
      "smd_constant_case": null,
      "ks": 0.4655636950108224,
      "wasserstein": 1.9017915118379198
    },
    {
      "feature": "underscore_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.23364695340501793,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.41876368519640356,
      "smd_constant_case": null,
      "ks": 0.14045698924731187,
      "wasserstein": 0.23364695340501784
    },
    {
      "feature": "path_slash_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 2.7004928315412187,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 2.217182130984554,
      "smd_constant_case": null,
      "ks": 0.9583333333333334,
      "wasserstein": 2.7004928315412187
    },
    {
      "feature": "digit_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 9.229166666666666,
      "development_mean": 0.05382311054363306,
      "signed_smd_commoncrawl_minus_development": 1.5579830020004186,
      "smd_constant_case": null,
      "ks": 0.8261410902865677,
      "wasserstein": 9.175343556123034
    },
    {
      "feature": "at_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.0013440860215053765,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.040177170184515394,
      "smd_constant_case": null,
      "ks": 0.0008960573476702871,
      "wasserstein": 0.0013440860215053752
    },
    {
      "feature": "question_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.11491935483870967,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.48558485176378746,
      "smd_constant_case": null,
      "ks": 0.10999103942652333,
      "wasserstein": 0.11491935483870974
    },
    {
      "feature": "equals_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.4464605734767025,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.2809028067887887,
      "smd_constant_case": null,
      "ks": 0.11223118279569888,
      "wasserstein": 0.44646057347670265
    },
    {
      "feature": "ampersand_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.3288530465949821,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.22689117506278123,
      "smd_constant_case": null,
      "ks": 0.06474014336917566,
      "wasserstein": 0.3288530465949824
    },
    {
      "feature": "percent_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.4390681003584229,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.21219385664307758,
      "smd_constant_case": null,
      "ks": 0.04793906810035842,
      "wasserstein": 0.43906810035842303
    },
    {
      "feature": "digit_ratio",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.15215031498680925,
      "development_mean": 0.003229014425558741,
      "signed_smd_commoncrawl_minus_development": 1.7693761944866941,
      "smd_constant_case": null,
      "ks": 0.8261410902865677,
      "wasserstein": 0.14892130056125052
    },
    {
      "feature": "special_char_ratio",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.1371672802152426,
      "development_mean": 0.12312569589956579,
      "signed_smd_commoncrawl_minus_development": 0.4075144924872632,
      "smd_constant_case": null,
      "ks": 0.29653047193439086,
      "wasserstein": 0.015378281976625155
    },
    {
      "feature": "path_depth",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 2.5403225806451615,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 2.118549199757351,
      "smd_constant_case": null,
      "ks": 0.9583333333333334,
      "wasserstein": 2.540322580645161
    },
    {
      "feature": "query_parameter_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.4388440860215054,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.2808059227158879,
      "smd_constant_case": null,
      "ks": 0.10999103942652333,
      "wasserstein": 0.4388440860215057
    },
    {
      "feature": "url_entropy",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 4.385854852883192,
      "development_mean": 3.3769372790570356,
      "signed_smd_commoncrawl_minus_development": 3.122145887566558,
      "smd_constant_case": null,
      "ks": 0.9131420959583558,
      "wasserstein": 1.0089175738261562
    },
    {
      "feature": "hostname_entropy",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 3.8393718658489138,
      "development_mean": 3.3769372790570356,
      "signed_smd_commoncrawl_minus_development": 1.5074145339881644,
      "smd_constant_case": null,
      "ks": 0.5765596801564156,
      "wasserstein": 0.4624345867918783
    },
    {
      "feature": "max_token_length",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 13.053091397849462,
      "development_mean": 10.481215930854981,
      "signed_smd_commoncrawl_minus_development": 0.4707686713963341,
      "smd_constant_case": null,
      "ks": 0.2585448218771942,
      "wasserstein": 2.5718754669944817
    },
    {
      "feature": "average_token_length",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 5.9703567025375195,
      "development_mean": 5.332807403606463,
      "signed_smd_commoncrawl_minus_development": 0.406284158565393,
      "smd_constant_case": null,
      "ks": 0.2583970668038189,
      "wasserstein": 0.640615271465221
    },
    {
      "feature": "uses_http_not_https",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.24596774193548387,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.8077167926397837,
      "smd_constant_case": null,
      "ks": 0.24596774193548387,
      "wasserstein": 0.24596774193548387
    },
    {
      "feature": "suspicious_token_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.01568100358422939,
      "development_mean": 0.0003928694200265187,
      "signed_smd_commoncrawl_minus_development": 0.1671863953196335,
      "smd_constant_case": null,
      "ks": 0.014840105490367739,
      "wasserstein": 0.015288134164202827
    },
    {
      "feature": "suspicious_token_ratio",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.0016675169225431657,
      "development_mean": 0.00010558365838839007,
      "signed_smd_commoncrawl_minus_development": 0.13882501576207867,
      "smd_constant_case": null,
      "ks": 0.014840105490367739,
      "wasserstein": 0.0015830280864228992
    },
    {
      "feature": "repeated_character_run_max",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 2.0454749103942653,
      "development_mean": 3.000049108677503,
      "signed_smd_commoncrawl_minus_development": -1.503267497184137,
      "smd_constant_case": null,
      "ks": 0.8261648745519713,
      "wasserstein": 1.1426480239389842
    },
    {
      "feature": "encoded_character_count",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.4390681003584229,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.21219385664307758,
      "smd_constant_case": null,
      "ks": 0.04793906810035842,
      "wasserstein": 0.43906810035842303
    },
    {
      "feature": "hostname_to_url_length_ratio",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.42511814500215234,
      "development_mean": 0.6974543738808923,
      "signed_smd_commoncrawl_minus_development": -2.4149802182704483,
      "smd_constant_case": null,
      "ks": 0.8426098018984113,
      "wasserstein": 0.27269572806803827
    },
    {
      "feature": "path_to_url_length_ratio",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.3968260662878887,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 3.1279289525910734,
      "smd_constant_case": null,
      "ks": 0.9583333333333334,
      "wasserstein": 0.3968260662878887
    },
    {
      "feature": "query_to_url_length_ratio",
      "development_source": "PhiUSIIL_BENIGN_VALIDATION",
      "commoncrawl_mean": 0.048307887824272276,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.43048258295009173,
      "smd_constant_case": null,
      "ks": 0.10999103942652333,
      "wasserstein": 0.048307887824272276
    },
    {
      "feature": "url_length",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 73.9910394265233,
      "development_mean": 20.543974376084346,
      "signed_smd_commoncrawl_minus_development": 1.6361891027195146,
      "smd_constant_case": null,
      "ks": 0.9774506684135779,
      "wasserstein": 53.44706505043895
    },
    {
      "feature": "hostname_length",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 27.136200716845877,
      "development_mean": 12.543974376084345,
      "signed_smd_commoncrawl_minus_development": 2.278277666073737,
      "smd_constant_case": null,
      "ks": 0.8645599094399695,
      "wasserstein": 14.592226340761535
    },
    {
      "feature": "path_length",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 30.018145161290324,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 1.873226979007101,
      "smd_constant_case": null,
      "ks": 0.9583333333333334,
      "wasserstein": 30.018145161290317
    },
    {
      "feature": "query_length",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 8.872087813620071,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.3140387974877243,
      "smd_constant_case": null,
      "ks": 0.10999103942652333,
      "wasserstein": 8.87208781362007
    },
    {
      "feature": "dot_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 2.953181003584229,
      "development_mean": 1.1013612705191511,
      "signed_smd_commoncrawl_minus_development": 2.0869213063152983,
      "smd_constant_case": null,
      "ks": 0.8995252797473581,
      "wasserstein": 1.8518197330650783
    },
    {
      "feature": "hyphen_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 1.9861111111111112,
      "development_mean": 0.09422127318830908,
      "signed_smd_commoncrawl_minus_development": 0.8827213085386845,
      "smd_constant_case": null,
      "ks": 0.45698287936123894,
      "wasserstein": 1.8918898379228017
    },
    {
      "feature": "underscore_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.23364695340501793,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.41876368519640356,
      "smd_constant_case": null,
      "ks": 0.14045698924731187,
      "wasserstein": 0.23364695340501784
    },
    {
      "feature": "path_slash_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 2.7004928315412187,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 2.217182130984554,
      "smd_constant_case": null,
      "ks": 0.9583333333333334,
      "wasserstein": 2.7004928315412187
    },
    {
      "feature": "digit_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 9.229166666666666,
      "development_mean": 0.1760976911784332,
      "signed_smd_commoncrawl_minus_development": 1.5329119162584255,
      "smd_constant_case": null,
      "ks": 0.7727525977650825,
      "wasserstein": 9.053068975488234
    },
    {
      "feature": "at_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.0013440860215053765,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.040177170184515394,
      "smd_constant_case": null,
      "ks": 0.0008960573476702871,
      "wasserstein": 0.0013440860215053752
    },
    {
      "feature": "question_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.11491935483870967,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.48558485176378746,
      "smd_constant_case": null,
      "ks": 0.10999103942652333,
      "wasserstein": 0.11491935483870974
    },
    {
      "feature": "equals_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.4464605734767025,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.2809028067887887,
      "smd_constant_case": null,
      "ks": 0.11223118279569888,
      "wasserstein": 0.44646057347670265
    },
    {
      "feature": "ampersand_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.3288530465949821,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.22689117506278123,
      "smd_constant_case": null,
      "ks": 0.06474014336917566,
      "wasserstein": 0.3288530465949824
    },
    {
      "feature": "percent_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.4390681003584229,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.21219385664307758,
      "smd_constant_case": null,
      "ks": 0.04793906810035842,
      "wasserstein": 0.43906810035842303
    },
    {
      "feature": "digit_ratio",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.15215031498680925,
      "development_mean": 0.015343688502231603,
      "signed_smd_commoncrawl_minus_development": 1.4632596798215767,
      "smd_constant_case": null,
      "ks": 0.7727525977650825,
      "wasserstein": 0.13749392440959174
    },
    {
      "feature": "special_char_ratio",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.1371672802152426,
      "development_mean": 0.10183513939818652,
      "signed_smd_commoncrawl_minus_development": 0.9876883796720834,
      "smd_constant_case": null,
      "ks": 0.5154326535112581,
      "wasserstein": 0.03555760834822021
    },
    {
      "feature": "path_depth",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 2.5403225806451615,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 2.118549199757351,
      "smd_constant_case": null,
      "ks": 0.9583333333333334,
      "wasserstein": 2.540322580645161
    },
    {
      "feature": "query_parameter_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.4388440860215054,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.2808059227158879,
      "smd_constant_case": null,
      "ks": 0.10999103942652333,
      "wasserstein": 0.4388440860215057
    },
    {
      "feature": "url_entropy",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 4.385854852883192,
      "development_mean": 3.1525231916246117,
      "signed_smd_commoncrawl_minus_development": 3.6383324334534506,
      "smd_constant_case": null,
      "ks": 0.9510357516477744,
      "wasserstein": 1.23333166125858
    },
    {
      "feature": "hostname_entropy",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 3.8393718658489138,
      "development_mean": 3.1525231916246117,
      "signed_smd_commoncrawl_minus_development": 2.1237708303989007,
      "smd_constant_case": null,
      "ks": 0.7388974930963045,
      "wasserstein": 0.6868486742243021
    },
    {
      "feature": "max_token_length",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 13.053091397849462,
      "development_mean": 8.05872147337515,
      "signed_smd_commoncrawl_minus_development": 0.9988003140835483,
      "smd_constant_case": null,
      "ks": 0.485016959676104,
      "wasserstein": 4.994369924474314
    },
    {
      "feature": "average_token_length",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 5.9703567025375195,
      "development_mean": 5.287470530034957,
      "signed_smd_commoncrawl_minus_development": 0.4023695692565465,
      "smd_constant_case": null,
      "ks": 0.31166442323468446,
      "wasserstein": 0.7123136120028234
    },
    {
      "feature": "uses_http_not_https",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.24596774193548387,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.8077167926397837,
      "smd_constant_case": null,
      "ks": 0.24596774193548387,
      "wasserstein": 0.24596774193548387
    },
    {
      "feature": "suspicious_token_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.01568100358422939,
      "development_mean": 0.001000934205258241,
      "signed_smd_commoncrawl_minus_development": 0.1576994030759941,
      "smd_constant_case": null,
      "ks": 0.014232040705135951,
      "wasserstein": 0.014680069378971039
    },
    {
      "feature": "suspicious_token_ratio",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.0016675169225431657,
      "development_mean": 0.00036144846831306064,
      "signed_smd_commoncrawl_minus_development": 0.09706538311592262,
      "smd_constant_case": null,
      "ks": 0.014232040705135951,
      "wasserstein": 0.001590189240642402
    },
    {
      "feature": "repeated_character_run_max",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 2.0454749103942653,
      "development_mean": 1.2067930068063526,
      "signed_smd_commoncrawl_minus_development": 1.1908986101890031,
      "smd_constant_case": null,
      "ks": 0.5805031828990211,
      "wasserstein": 0.8386819035879127
    },
    {
      "feature": "encoded_character_count",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.4390681003584229,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.21219385664307758,
      "smd_constant_case": null,
      "ks": 0.04793906810035842,
      "wasserstein": 0.43906810035842303
    },
    {
      "feature": "hostname_to_url_length_ratio",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.42511814500215234,
      "development_mean": 0.5973153967720063,
      "signed_smd_commoncrawl_minus_development": -1.4586922126446258,
      "smd_constant_case": null,
      "ks": 0.6307504387607645,
      "wasserstein": 0.17444616829884663
    },
    {
      "feature": "path_to_url_length_ratio",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.3968260662878887,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 3.1279289525910734,
      "smd_constant_case": null,
      "ks": 0.9583333333333334,
      "wasserstein": 0.3968260662878887
    },
    {
      "feature": "query_to_url_length_ratio",
      "development_source": "TRANCO_PROXY_VALIDATION",
      "commoncrawl_mean": 0.048307887824272276,
      "development_mean": 0.0,
      "signed_smd_commoncrawl_minus_development": 0.43048258295009173,
      "smd_constant_case": null,
      "ks": 0.10999103942652333,
      "wasserstein": 0.048307887824272276
    }
  ]
}
```

## Frozen logistic decomposition

```json
{
  "intercept": 8.616812473887073,
  "all_features": [
    {
      "feature": "url_length",
      "coefficient": 5.910558254473384,
      "mean_contribution": 5.277689448254125,
      "median_contribution": 3.5381003337999504,
      "mean_positive_part": 5.298500298355328,
      "mean_negative_part": -0.020810850101202608,
      "top3_positive_percentage": 20.31810035842294
    },
    {
      "feature": "hostname_length",
      "coefficient": 4.092177688786664,
      "mean_contribution": 3.36366269504365,
      "median_contribution": 2.885198869909623,
      "mean_positive_part": 3.4736510605868536,
      "mean_negative_part": -0.10998836554320393,
      "top3_positive_percentage": 18.772401433691755
    },
    {
      "feature": "path_length",
      "coefficient": 3.019765279350315,
      "mean_contribution": 2.870332292486932,
      "median_contribution": 2.1592222715494063,
      "mean_positive_part": 2.899254350911835,
      "mean_negative_part": -0.02892205842490301,
      "top3_positive_percentage": 2.217741935483871
    },
    {
      "feature": "query_length",
      "coefficient": 4.682704916340423,
      "mean_contribution": 0.9107730982771411,
      "median_contribution": -0.5417370396598479,
      "mean_positive_part": 1.3929239178489548,
      "mean_negative_part": -0.4821508195718135,
      "top3_positive_percentage": 3.696236559139785
    },
    {
      "feature": "dot_count",
      "coefficient": -2.13133858816618,
      "mean_contribution": -2.2897162591896594,
      "median_contribution": -2.393451875107399,
      "mean_positive_part": 0.0009130352834563404,
      "mean_negative_part": -2.290629294473115,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "hyphen_count",
      "coefficient": -4.254769692482634,
      "mean_contribution": -4.439505062230995,
      "median_contribution": -1.6637562183674073,
      "mean_positive_part": 0.5283554877528576,
      "mean_negative_part": -4.967860549983851,
      "top3_positive_percentage": 0.38082437275985664
    },
    {
      "feature": "underscore_count",
      "coefficient": 0.006338628281270128,
      "mean_contribution": 0.0017098054496224697,
      "median_contribution": -0.0006012957535057785,
      "mean_positive_part": 0.0022266450119436325,
      "mean_negative_part": -0.0005168395623211631,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "path_slash_count",
      "coefficient": 3.6291986364852353,
      "mean_contribution": 7.546506256152187,
      "median_contribution": 5.234659558313642,
      "mean_positive_part": 7.603421609399389,
      "mean_negative_part": -0.05691535324720189,
      "top3_positive_percentage": 37.02956989247312
    },
    {
      "feature": "digit_count",
      "coefficient": 14.761714209206007,
      "mean_contribution": 9.023945805263033,
      "median_contribution": 7.427127536290461,
      "mean_positive_part": 9.534773102535869,
      "mean_negative_part": -0.510827297272839,
      "top3_positive_percentage": 45.99014336917563
    },
    {
      "feature": "at_count",
      "coefficient": 0.2942507933413605,
      "mean_contribution": -0.008871472935807426,
      "median_contribution": -0.01572945425577032,
      "mean_positive_part": 0.006843886826902171,
      "mean_negative_part": -0.015715359762709595,
      "top3_positive_percentage": 0.022401433691756272
    },
    {
      "feature": "question_count",
      "coefficient": 1.5551524166336719,
      "mean_contribution": 0.4487244904127958,
      "median_contribution": -0.32865373823988275,
      "mean_positive_part": 0.7412292623722612,
      "mean_negative_part": -0.2925047719594655,
      "top3_positive_percentage": 1.7473118279569892
    },
    {
      "feature": "equals_count",
      "coefficient": 0.9421942442035776,
      "mean_contribution": 0.29755667087886367,
      "median_contribution": -0.11392998992946336,
      "mean_positive_part": 0.3987001632826413,
      "mean_negative_part": -0.10114349240377762,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "ampersand_count",
      "coefficient": 0.3315187883197386,
      "mean_contribution": 0.1349781939521231,
      "median_contribution": -0.04057778382920246,
      "mean_positive_part": 0.1729289662386196,
      "mean_negative_part": -0.03795077228649649,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "percent_count",
      "coefficient": 0.0027373868987104867,
      "mean_contribution": 0.0010857006984183381,
      "median_contribution": -0.00010007782209843788,
      "mean_positive_part": 0.0011809808829878635,
      "mean_negative_part": -9.528018456952532e-05,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "digit_ratio",
      "coefficient": -0.8127582172109088,
      "mean_contribution": -0.9924973893861722,
      "median_contribution": -0.7871657462637673,
      "mean_positive_part": 0.0636991622593988,
      "mean_negative_part": -1.0561965516455711,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "special_char_ratio",
      "coefficient": 0.9985713746030971,
      "mean_contribution": 0.501848747467898,
      "median_contribution": 0.48152030930966166,
      "mean_positive_part": 0.6348589813831065,
      "mean_negative_part": -0.13301023391520855,
      "top3_positive_percentage": 0.044802867383512544
    },
    {
      "feature": "path_depth",
      "coefficient": 3.776557410315063,
      "mean_contribution": 7.811458298719691,
      "median_contribution": 5.848079516104845,
      "mean_positive_part": 7.8705980025983076,
      "mean_negative_part": -0.05913970387861712,
      "top3_positive_percentage": 53.53942652329749
    },
    {
      "feature": "query_parameter_count",
      "coefficient": 0.7474694797439865,
      "mean_contribution": 0.31495686764049136,
      "median_contribution": -0.12043004193789966,
      "mean_positive_part": 0.4221406840874617,
      "mean_negative_part": -0.10718381644697028,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "url_entropy",
      "coefficient": 0.12265484248021964,
      "mean_contribution": 0.16781973782376122,
      "median_contribution": 0.17274060267655786,
      "mean_positive_part": 0.1679730188651491,
      "mean_negative_part": -0.00015328104138787125,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "hostname_entropy",
      "coefficient": 0.09841401966109121,
      "mean_contribution": 0.09983150510927333,
      "median_contribution": 0.09628058581028312,
      "mean_positive_part": 0.10071010156000877,
      "mean_negative_part": -0.0008785964507354466,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "max_token_length",
      "coefficient": -8.122960902497164,
      "mean_contribution": -0.3321816786998987,
      "median_contribution": 0.6950558019244871,
      "mean_positive_part": 0.8228542097634897,
      "mean_negative_part": -1.1550358884633884,
      "top3_positive_percentage": 3.718637992831541
    },
    {
      "feature": "average_token_length",
      "coefficient": -0.3628687249881689,
      "mean_contribution": -0.028089517127634252,
      "median_contribution": 0.020862725664982967,
      "mean_positive_part": 0.06734028937240925,
      "mean_negative_part": -0.09542980650004351,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "uses_http_not_https",
      "coefficient": 5.664131030161924,
      "mean_contribution": 1.7843031398122748,
      "median_contribution": -2.261426768809898,
      "mean_positive_part": 3.4894918727455444,
      "mean_negative_part": -1.7051887329332698,
      "top3_positive_percentage": 22.871863799283155
    },
    {
      "feature": "suspicious_token_count",
      "coefficient": 1.062904299204954,
      "mean_contribution": -0.042454524903847934,
      "median_contribution": -0.13930848667469514,
      "mean_positive_part": 0.09473187908852661,
      "mean_negative_part": -0.13718640399237456,
      "top3_positive_percentage": 0.6944444444444444
    },
    {
      "feature": "suspicious_token_ratio",
      "coefficient": -0.35725202699071446,
      "mean_contribution": 0.021531876412785003,
      "median_contribution": 0.044406406751312306,
      "mean_positive_part": 0.0437299650714088,
      "mean_negative_part": -0.022198088658623803,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "repeated_character_run_max",
      "coefficient": -1.5621277985614765,
      "mean_contribution": 0.2081077968530414,
      "median_contribution": 0.28410013020902786,
      "mean_positive_part": 0.6064397335787848,
      "mean_negative_part": -0.39833193672574335,
      "top3_positive_percentage": 1.3888888888888888
    },
    {
      "feature": "encoded_character_count",
      "coefficient": 0.0027373868987104867,
      "mean_contribution": 0.0010857006984183381,
      "median_contribution": -0.00010007782209843788,
      "mean_positive_part": 0.0011809808829878635,
      "mean_negative_part": -9.528018456952532e-05,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "hostname_to_url_length_ratio",
      "coefficient": 3.8989558055429714,
      "mean_contribution": -4.277604296803716,
      "median_contribution": -4.836616459739075,
      "mean_positive_part": 0.1884841022484803,
      "mean_negative_part": -4.466088399052197,
      "top3_positive_percentage": 2.7329749103942653
    },
    {
      "feature": "path_to_url_length_ratio",
      "coefficient": 6.730934698718426,
      "mean_contribution": 12.337404527645514,
      "median_contribution": 12.941263957914533,
      "mean_positive_part": 12.464494777889175,
      "mean_negative_part": -0.12709025024366033,
      "top3_positive_percentage": 80.91397849462365
    },
    {
      "feature": "query_to_url_length_ratio",
      "coefficient": 2.768302951712638,
      "mean_contribution": 0.85590935732131,
      "median_contribution": -0.5210358579926452,
      "mean_positive_part": 1.3196359397148536,
      "mean_negative_part": -0.46372658239354375,
      "top3_positive_percentage": 3.9202508960573477
    }
  ],
  "top15_positive_by_mean_positive_part": [
    {
      "feature": "path_to_url_length_ratio",
      "coefficient": 6.730934698718426,
      "mean_contribution": 12.337404527645514,
      "median_contribution": 12.941263957914533,
      "mean_positive_part": 12.464494777889175,
      "mean_negative_part": -0.12709025024366033,
      "top3_positive_percentage": 80.91397849462365
    },
    {
      "feature": "digit_count",
      "coefficient": 14.761714209206007,
      "mean_contribution": 9.023945805263033,
      "median_contribution": 7.427127536290461,
      "mean_positive_part": 9.534773102535869,
      "mean_negative_part": -0.510827297272839,
      "top3_positive_percentage": 45.99014336917563
    },
    {
      "feature": "path_depth",
      "coefficient": 3.776557410315063,
      "mean_contribution": 7.811458298719691,
      "median_contribution": 5.848079516104845,
      "mean_positive_part": 7.8705980025983076,
      "mean_negative_part": -0.05913970387861712,
      "top3_positive_percentage": 53.53942652329749
    },
    {
      "feature": "path_slash_count",
      "coefficient": 3.6291986364852353,
      "mean_contribution": 7.546506256152187,
      "median_contribution": 5.234659558313642,
      "mean_positive_part": 7.603421609399389,
      "mean_negative_part": -0.05691535324720189,
      "top3_positive_percentage": 37.02956989247312
    },
    {
      "feature": "url_length",
      "coefficient": 5.910558254473384,
      "mean_contribution": 5.277689448254125,
      "median_contribution": 3.5381003337999504,
      "mean_positive_part": 5.298500298355328,
      "mean_negative_part": -0.020810850101202608,
      "top3_positive_percentage": 20.31810035842294
    },
    {
      "feature": "uses_http_not_https",
      "coefficient": 5.664131030161924,
      "mean_contribution": 1.7843031398122748,
      "median_contribution": -2.261426768809898,
      "mean_positive_part": 3.4894918727455444,
      "mean_negative_part": -1.7051887329332698,
      "top3_positive_percentage": 22.871863799283155
    },
    {
      "feature": "hostname_length",
      "coefficient": 4.092177688786664,
      "mean_contribution": 3.36366269504365,
      "median_contribution": 2.885198869909623,
      "mean_positive_part": 3.4736510605868536,
      "mean_negative_part": -0.10998836554320393,
      "top3_positive_percentage": 18.772401433691755
    },
    {
      "feature": "path_length",
      "coefficient": 3.019765279350315,
      "mean_contribution": 2.870332292486932,
      "median_contribution": 2.1592222715494063,
      "mean_positive_part": 2.899254350911835,
      "mean_negative_part": -0.02892205842490301,
      "top3_positive_percentage": 2.217741935483871
    },
    {
      "feature": "query_length",
      "coefficient": 4.682704916340423,
      "mean_contribution": 0.9107730982771411,
      "median_contribution": -0.5417370396598479,
      "mean_positive_part": 1.3929239178489548,
      "mean_negative_part": -0.4821508195718135,
      "top3_positive_percentage": 3.696236559139785
    },
    {
      "feature": "query_to_url_length_ratio",
      "coefficient": 2.768302951712638,
      "mean_contribution": 0.85590935732131,
      "median_contribution": -0.5210358579926452,
      "mean_positive_part": 1.3196359397148536,
      "mean_negative_part": -0.46372658239354375,
      "top3_positive_percentage": 3.9202508960573477
    },
    {
      "feature": "max_token_length",
      "coefficient": -8.122960902497164,
      "mean_contribution": -0.3321816786998987,
      "median_contribution": 0.6950558019244871,
      "mean_positive_part": 0.8228542097634897,
      "mean_negative_part": -1.1550358884633884,
      "top3_positive_percentage": 3.718637992831541
    },
    {
      "feature": "question_count",
      "coefficient": 1.5551524166336719,
      "mean_contribution": 0.4487244904127958,
      "median_contribution": -0.32865373823988275,
      "mean_positive_part": 0.7412292623722612,
      "mean_negative_part": -0.2925047719594655,
      "top3_positive_percentage": 1.7473118279569892
    },
    {
      "feature": "special_char_ratio",
      "coefficient": 0.9985713746030971,
      "mean_contribution": 0.501848747467898,
      "median_contribution": 0.48152030930966166,
      "mean_positive_part": 0.6348589813831065,
      "mean_negative_part": -0.13301023391520855,
      "top3_positive_percentage": 0.044802867383512544
    },
    {
      "feature": "repeated_character_run_max",
      "coefficient": -1.5621277985614765,
      "mean_contribution": 0.2081077968530414,
      "median_contribution": 0.28410013020902786,
      "mean_positive_part": 0.6064397335787848,
      "mean_negative_part": -0.39833193672574335,
      "top3_positive_percentage": 1.3888888888888888
    },
    {
      "feature": "hyphen_count",
      "coefficient": -4.254769692482634,
      "mean_contribution": -4.439505062230995,
      "median_contribution": -1.6637562183674073,
      "mean_positive_part": 0.5283554877528576,
      "mean_negative_part": -4.967860549983851,
      "top3_positive_percentage": 0.38082437275985664
    }
  ],
  "top15_negative_by_mean_negative_part": [
    {
      "feature": "hyphen_count",
      "coefficient": -4.254769692482634,
      "mean_contribution": -4.439505062230995,
      "median_contribution": -1.6637562183674073,
      "mean_positive_part": 0.5283554877528576,
      "mean_negative_part": -4.967860549983851,
      "top3_positive_percentage": 0.38082437275985664
    },
    {
      "feature": "hostname_to_url_length_ratio",
      "coefficient": 3.8989558055429714,
      "mean_contribution": -4.277604296803716,
      "median_contribution": -4.836616459739075,
      "mean_positive_part": 0.1884841022484803,
      "mean_negative_part": -4.466088399052197,
      "top3_positive_percentage": 2.7329749103942653
    },
    {
      "feature": "dot_count",
      "coefficient": -2.13133858816618,
      "mean_contribution": -2.2897162591896594,
      "median_contribution": -2.393451875107399,
      "mean_positive_part": 0.0009130352834563404,
      "mean_negative_part": -2.290629294473115,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "uses_http_not_https",
      "coefficient": 5.664131030161924,
      "mean_contribution": 1.7843031398122748,
      "median_contribution": -2.261426768809898,
      "mean_positive_part": 3.4894918727455444,
      "mean_negative_part": -1.7051887329332698,
      "top3_positive_percentage": 22.871863799283155
    },
    {
      "feature": "max_token_length",
      "coefficient": -8.122960902497164,
      "mean_contribution": -0.3321816786998987,
      "median_contribution": 0.6950558019244871,
      "mean_positive_part": 0.8228542097634897,
      "mean_negative_part": -1.1550358884633884,
      "top3_positive_percentage": 3.718637992831541
    },
    {
      "feature": "digit_ratio",
      "coefficient": -0.8127582172109088,
      "mean_contribution": -0.9924973893861722,
      "median_contribution": -0.7871657462637673,
      "mean_positive_part": 0.0636991622593988,
      "mean_negative_part": -1.0561965516455711,
      "top3_positive_percentage": 0.0
    },
    {
      "feature": "digit_count",
      "coefficient": 14.761714209206007,
      "mean_contribution": 9.023945805263033,
      "median_contribution": 7.427127536290461,
      "mean_positive_part": 9.534773102535869,
      "mean_negative_part": -0.510827297272839,
      "top3_positive_percentage": 45.99014336917563
    },
    {
      "feature": "query_length",
      "coefficient": 4.682704916340423,
      "mean_contribution": 0.9107730982771411,
      "median_contribution": -0.5417370396598479,
      "mean_positive_part": 1.3929239178489548,
      "mean_negative_part": -0.4821508195718135,
      "top3_positive_percentage": 3.696236559139785
    },
    {
      "feature": "query_to_url_length_ratio",
      "coefficient": 2.768302951712638,
      "mean_contribution": 0.85590935732131,
      "median_contribution": -0.5210358579926452,
      "mean_positive_part": 1.3196359397148536,
      "mean_negative_part": -0.46372658239354375,
      "top3_positive_percentage": 3.9202508960573477
    },
    {
      "feature": "repeated_character_run_max",
      "coefficient": -1.5621277985614765,
      "mean_contribution": 0.2081077968530414,
      "median_contribution": 0.28410013020902786,
      "mean_positive_part": 0.6064397335787848,
      "mean_negative_part": -0.39833193672574335,
      "top3_positive_percentage": 1.3888888888888888
    },
    {
      "feature": "question_count",
      "coefficient": 1.5551524166336719,
      "mean_contribution": 0.4487244904127958,
      "median_contribution": -0.32865373823988275,
      "mean_positive_part": 0.7412292623722612,
      "mean_negative_part": -0.2925047719594655,
      "top3_positive_percentage": 1.7473118279569892
    },
    {
      "feature": "suspicious_token_count",
      "coefficient": 1.062904299204954,
      "mean_contribution": -0.042454524903847934,
      "median_contribution": -0.13930848667469514,
      "mean_positive_part": 0.09473187908852661,
      "mean_negative_part": -0.13718640399237456,
      "top3_positive_percentage": 0.6944444444444444
    },
    {
      "feature": "special_char_ratio",
      "coefficient": 0.9985713746030971,
      "mean_contribution": 0.501848747467898,
      "median_contribution": 0.48152030930966166,
      "mean_positive_part": 0.6348589813831065,
      "mean_negative_part": -0.13301023391520855,
      "top3_positive_percentage": 0.044802867383512544
    },
    {
      "feature": "path_to_url_length_ratio",
      "coefficient": 6.730934698718426,
      "mean_contribution": 12.337404527645514,
      "median_contribution": 12.941263957914533,
      "mean_positive_part": 12.464494777889175,
      "mean_negative_part": -0.12709025024366033,
      "top3_positive_percentage": 80.91397849462365
    },
    {
      "feature": "hostname_length",
      "coefficient": 4.092177688786664,
      "mean_contribution": 3.36366269504365,
      "median_contribution": 2.885198869909623,
      "mean_positive_part": 3.4736510605868536,
      "mean_negative_part": -0.10998836554320393,
      "top3_positive_percentage": 18.772401433691755
    }
  ]
}
```

Per-URL contributions, top five strictly positive/negative features, intercept/logit/score are in `v4_commoncrawl_contributions.csv`. Top-3 percentages count strictly positive contributors only, stable schema-order tie breaks. Contributions sum in log-odds space; sigmoid saturation hides very large margins. Feature contributions depend on correlated predictors and the scaler reference, and are not independently causal.

## Deep-link subgroups

```json
{
  "ROOT_LIKE": {
    "routing": {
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
    },
    "feature_distributions": {
      "url_length": {
        "mean": 35.792307692307695,
        "p10": 26.0,
        "p25": 29.0,
        "median": 35.0,
        "p75": 40.75,
        "p90": 47.20000000000002,
        "p99": 62.0
      },
      "hostname_length": {
        "mean": 27.946153846153845,
        "p10": 18.0,
        "p25": 21.25,
        "median": 27.5,
        "p75": 32.0,
        "p90": 40.0,
        "p99": 54.709999999999994
      },
      "path_length": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "query_length": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "dot_count": {
        "mean": 2.3230769230769233,
        "p10": 2.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 2.75,
        "p90": 3.0,
        "p99": 4.0
      },
      "hyphen_count": {
        "mean": 0.5384615384615384,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 1.0,
        "p90": 2.0,
        "p99": 4.0
      },
      "underscore_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "path_slash_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "digit_count": {
        "mean": 4.2153846153846155,
        "p10": 0.0,
        "p25": 0.0,
        "median": 3.0,
        "p75": 6.0,
        "p90": 11.0,
        "p99": 18.0
      },
      "at_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "question_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "equals_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "ampersand_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "percent_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "digit_ratio": {
        "mean": 0.14990041637076781,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.11583184450864792,
        "p75": 0.27272728085517883,
        "p90": 0.3779310405254364,
        "p99": 0.5
      },
      "special_char_ratio": {
        "mean": 0.1054722250940708,
        "p10": 0.06666667014360428,
        "p25": 0.08083333261311054,
        "median": 0.10526315867900848,
        "p75": 0.12765957415103912,
        "p90": 0.1428571492433548,
        "p99": 0.1644696997106075
      },
      "path_depth": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "query_parameter_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "url_entropy": {
        "mean": 3.8830177508867703,
        "p10": 3.5167235136032104,
        "p25": 3.648590862751007,
        "median": 3.848879814147949,
        "p75": 4.1037760972976685,
        "p90": 4.3563377380371096,
        "p99": 4.7005007505416865
      },
      "hostname_entropy": {
        "mean": 3.871840376120347,
        "p10": 3.5167235136032104,
        "p25": 3.648590862751007,
        "median": 3.848879814147949,
        "p75": 4.099678039550781,
        "p90": 4.28145170211792,
        "p99": 4.49553575515747
      },
      "max_token_length": {
        "mean": 11.892307692307693,
        "p10": 7.0,
        "p25": 8.25,
        "median": 10.0,
        "p75": 16.0,
        "p90": 18.10000000000001,
        "p99": 24.0
      },
      "average_token_length": {
        "mean": 6.64489012498122,
        "p10": 4.662499856948853,
        "p25": 5.199999809265137,
        "median": 6.0,
        "p75": 8.0,
        "p90": 9.666666984558105,
        "p99": 11.570000133514402
      },
      "uses_http_not_https": {
        "mean": 0.4,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 1.0,
        "p90": 1.0,
        "p99": 1.0
      },
      "suspicious_token_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "suspicious_token_ratio": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "repeated_character_run_max": {
        "mean": 1.6538461538461537,
        "p10": 1.0,
        "p25": 1.0,
        "median": 2.0,
        "p75": 2.0,
        "p90": 2.0,
        "p99": 4.709999999999994
      },
      "encoded_character_count": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "hostname_to_url_length_ratio": {
        "mean": 0.7686673797093905,
        "p10": 0.692307710647583,
        "p25": 0.7307692170143127,
        "median": 0.7759856581687927,
        "p75": 0.8053862005472183,
        "p90": 0.849056601524353,
        "p99": 0.8743409097194671
      },
      "path_to_url_length_ratio": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "query_to_url_length_ratio": {
        "mean": 0.0,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      }
    }
  },
  "HAS_PATH": {
    "routing": {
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
    "feature_distributions": {
      "url_length": {
        "mean": 75.34829359513792,
        "p10": 43.0,
        "p25": 51.0,
        "median": 62.0,
        "p75": 85.0,
        "p90": 118.0,
        "p99": 308.4599999999991
      },
      "hostname_length": {
        "mean": 27.096774193548388,
        "p10": 18.0,
        "p25": 22.0,
        "median": 25.0,
        "p75": 30.0,
        "p90": 39.0,
        "p99": 54.0
      },
      "path_length": {
        "mean": 31.32328190743338,
        "p10": 11.0,
        "p25": 16.0,
        "median": 26.0,
        "p75": 39.0,
        "p90": 61.0,
        "p99": 112.0
      },
      "query_length": {
        "mean": 9.00818139317438,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 6.0,
        "p99": 248.14999999999782
      },
      "dot_count": {
        "mean": 2.9679756895745677,
        "p10": 2.0,
        "p25": 2.0,
        "median": 3.0,
        "p75": 3.0,
        "p90": 5.0,
        "p99": 7.0
      },
      "hyphen_count": {
        "mean": 2.056100981767181,
        "p10": 0.0,
        "p25": 0.0,
        "median": 1.0,
        "p75": 3.0,
        "p90": 6.0,
        "p99": 14.0
      },
      "underscore_count": {
        "mean": 0.24333800841514727,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 1.0,
        "p99": 3.0
      },
      "path_slash_count": {
        "mean": 2.8179055633473586,
        "p10": 1.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 4.0,
        "p90": 5.0,
        "p99": 7.0
      },
      "digit_count": {
        "mean": 9.311827956989248,
        "p10": 0.0,
        "p25": 3.0,
        "median": 8.0,
        "p75": 14.0,
        "p90": 18.0,
        "p99": 38.0
      },
      "at_count": {
        "mean": 0.001402524544179523,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "question_count": {
        "mean": 0.10682561944834035,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 1.0,
        "p99": 1.0
      },
      "equals_count": {
        "mean": 0.4438990182328191,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 1.0,
        "p99": 17.0
      },
      "ampersand_count": {
        "mean": 0.3342683496961197,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 16.0
      },
      "percent_count": {
        "mean": 0.4581580177653109,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 12.0
      },
      "digit_ratio": {
        "mean": 0.1508098969511625,
        "p10": 0.0,
        "p25": 0.05000000074505806,
        "median": 0.12903225421905518,
        "p75": 0.2571428716182709,
        "p90": 0.3205128312110901,
        "p99": 0.3928571343421936
      },
      "special_char_ratio": {
        "mean": 0.1380851184126371,
        "p10": 0.09615384787321091,
        "p25": 0.11940298229455948,
        "median": 0.13725490868091583,
        "p75": 0.1568627506494522,
        "p90": 0.17588122934103012,
        "p99": 0.23076923191547394
      },
      "path_depth": {
        "mean": 2.6507713884992987,
        "p10": 1.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 4.0,
        "p90": 5.0,
        "p99": 7.0
      },
      "query_parameter_count": {
        "mean": 0.4359513791491351,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 1.0,
        "p99": 17.0
      },
      "url_entropy": {
        "mean": 4.398193793689162,
        "p10": 4.009213638305664,
        "p25": 4.187897086143494,
        "median": 4.412741184234619,
        "p75": 4.578521370887756,
        "p90": 4.745240306854249,
        "p99": 5.497379307746886
      },
      "hostname_entropy": {
        "mean": 3.833975100305494,
        "p10": 3.419381856918335,
        "p25": 3.672905683517456,
        "median": 3.8230679035186768,
        "p75": 3.957852602005005,
        "p90": 4.227567195892334,
        "p99": 4.431623458862305
      },
      "max_token_length": {
        "mean": 13.066386161757832,
        "p10": 8.0,
        "p25": 9.0,
        "median": 11.0,
        "p75": 14.0,
        "p90": 20.0,
        "p99": 39.0
      },
      "average_token_length": {
        "mean": 5.957917607181704,
        "p10": 4.4396826267242435,
        "p25": 4.86497163772583,
        "median": 5.625,
        "p75": 6.599999904632568,
        "p90": 8.199999809265137,
        "p99": 10.399999618530273
      },
      "uses_http_not_https": {
        "mean": 0.23585787751285647,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 1.0,
        "p99": 1.0
      },
      "suspicious_token_count": {
        "mean": 0.016362786348761104,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 1.0
      },
      "suspicious_token_ratio": {
        "mean": 0.0017400176583059121,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0714285746216774
      },
      "repeated_character_run_max": {
        "mean": 2.0614773258532026,
        "p10": 1.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 2.0,
        "p90": 3.0,
        "p99": 6.0
      },
      "encoded_character_count": {
        "mean": 0.4581580177653109,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 12.0
      },
      "hostname_to_url_length_ratio": {
        "mean": 0.41372992499596944,
        "p10": 0.24657534062862396,
        "p25": 0.318991556763649,
        "median": 0.4000000059604645,
        "p75": 0.5178571343421936,
        "p90": 0.5957446694374084,
        "p99": 0.7121211886405945
      },
      "path_to_url_length_ratio": {
        "mean": 0.4140793735177969,
        "p10": 0.20636605322361,
        "p25": 0.2954545319080353,
        "median": 0.42222222685813904,
        "p75": 0.5189873576164246,
        "p90": 0.6346153616905212,
        "p99": 0.7678533190488808
      },
      "query_to_url_length_ratio": {
        "mean": 0.04643224227638822,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.07058823853731155,
        "p99": 0.8147102838754652
      }
    }
  },
  "HAS_QUERY": {
    "routing": {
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
    "feature_distributions": {
      "url_length": {
        "mean": 141.5295315682281,
        "p10": 61.0,
        "p25": 72.5,
        "median": 125.0,
        "p75": 147.0,
        "p90": 299.0,
        "p99": 415.4000000000001
      },
      "hostname_length": {
        "mean": 26.63340122199593,
        "p10": 18.0,
        "p25": 22.0,
        "median": 28.0,
        "p75": 29.0,
        "p90": 38.0,
        "p99": 41.0
      },
      "path_length": {
        "mean": 25.071283095723015,
        "p10": 0.0,
        "p25": 16.0,
        "median": 23.0,
        "p75": 32.0,
        "p90": 49.0,
        "p99": 86.10000000000002
      },
      "query_length": {
        "mean": 80.66191446028513,
        "p10": 7.0,
        "p25": 18.5,
        "median": 53.0,
        "p75": 92.0,
        "p90": 242.0,
        "p99": 359.4000000000001
      },
      "dot_count": {
        "mean": 4.059063136456212,
        "p10": 2.0,
        "p25": 2.0,
        "median": 4.0,
        "p75": 6.0,
        "p90": 7.0,
        "p99": 11.0
      },
      "hyphen_count": {
        "mean": 1.659877800407332,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 1.0,
        "p90": 4.0,
        "p99": 21.0
      },
      "underscore_count": {
        "mean": 0.5112016293279023,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 1.0,
        "p90": 1.0,
        "p99": 7.0
      },
      "path_slash_count": {
        "mean": 2.360488798370672,
        "p10": 0.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 4.0,
        "p90": 4.0,
        "p99": 7.0
      },
      "digit_count": {
        "mean": 16.083503054989816,
        "p10": 1.0,
        "p25": 6.0,
        "median": 14.0,
        "p75": 22.0,
        "p90": 32.0,
        "p99": 57.0
      },
      "at_count": {
        "mean": 0.008146639511201629,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "question_count": {
        "mean": 1.044806517311609,
        "p10": 1.0,
        "p25": 1.0,
        "median": 1.0,
        "p75": 1.0,
        "p90": 1.0,
        "p99": 2.0
      },
      "equals_count": {
        "mean": 4.0,
        "p10": 1.0,
        "p25": 1.0,
        "median": 2.0,
        "p75": 2.0,
        "p90": 17.0,
        "p99": 18.0
      },
      "ampersand_count": {
        "mean": 2.989816700610998,
        "p10": 0.0,
        "p25": 0.0,
        "median": 1.0,
        "p75": 1.0,
        "p90": 16.0,
        "p99": 16.0
      },
      "percent_count": {
        "mean": 2.7556008146639512,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 4.0,
        "p90": 9.0,
        "p99": 30.100000000000023
      },
      "digit_ratio": {
        "mean": 0.1336686683613845,
        "p10": 0.016393441706895828,
        "p25": 0.054054055362939835,
        "median": 0.11357340961694717,
        "p75": 0.1764705926179886,
        "p90": 0.31168830394744873,
        "p99": 0.3609537899494172
      },
      "special_char_ratio": {
        "mean": 0.15291185070079602,
        "p10": 0.09917355328798294,
        "p25": 0.11933451890945435,
        "median": 0.15094339847564697,
        "p75": 0.1806860864162445,
        "p90": 0.20795106887817383,
        "p99": 0.2527331918478014
      },
      "path_depth": {
        "mean": 2.3380855397148674,
        "p10": 0.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 4.0,
        "p90": 4.0,
        "p99": 7.0
      },
      "query_parameter_count": {
        "mean": 3.989816700610998,
        "p10": 1.0,
        "p25": 1.0,
        "median": 2.0,
        "p75": 2.0,
        "p90": 17.0,
        "p99": 17.0
      },
      "url_entropy": {
        "mean": 4.8146929760328865,
        "p10": 4.392055034637451,
        "p25": 4.614344120025635,
        "median": 4.81165075302124,
        "p75": 4.946226119995117,
        "p90": 5.477055549621582,
        "p99": 5.618141222000122
      },
      "hostname_entropy": {
        "mean": 3.804618559641168,
        "p10": 3.419381856918335,
        "p25": 3.6012275218963623,
        "median": 3.757925510406494,
        "p75": 3.9402945041656494,
        "p90": 4.280394554138184,
        "p99": 4.521640777587891
      },
      "max_token_length": {
        "mean": 18.45621181262729,
        "p10": 10.0,
        "p25": 13.0,
        "median": 16.0,
        "p75": 20.0,
        "p90": 39.0,
        "p99": 39.0
      },
      "average_token_length": {
        "mean": 5.874542211078092,
        "p10": 4.0625,
        "p25": 4.833333492279053,
        "median": 5.222222328186035,
        "p75": 7.098412752151489,
        "p90": 8.714285850524902,
        "p99": 10.090909004211426
      },
      "uses_http_not_https": {
        "mean": 0.2606924643584521,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 1.0,
        "p90": 1.0,
        "p99": 1.0
      },
      "suspicious_token_count": {
        "mean": 0.020366598778004074,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 1.0
      },
      "suspicious_token_ratio": {
        "mean": 0.0010324448495041085,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.05000000074505806
      },
      "repeated_character_run_max": {
        "mean": 2.254582484725051,
        "p10": 1.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 3.0,
        "p90": 3.0,
        "p99": 3.0
      },
      "encoded_character_count": {
        "mean": 2.7556008146639512,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 4.0,
        "p90": 9.0,
        "p99": 30.100000000000023
      },
      "hostname_to_url_length_ratio": {
        "mean": 0.2631343296158095,
        "p10": 0.07744107395410538,
        "p25": 0.13953489065170288,
        "median": 0.27184465527534485,
        "p75": 0.34117648005485535,
        "p90": 0.4516128897666931,
        "p99": 0.6666666865348816
      },
      "path_to_url_length_ratio": {
        "mean": 0.20605242277387445,
        "p10": 0.0,
        "p25": 0.07856499776244164,
        "median": 0.16239316761493683,
        "p75": 0.31111112236976624,
        "p90": 0.42105263471603394,
        "p99": 0.6071428656578064
      },
      "query_to_url_length_ratio": {
        "mean": 0.4391983935795345,
        "p10": 0.11363636702299118,
        "p25": 0.2786885201931,
        "median": 0.41085270047187805,
        "p75": 0.5894736647605896,
        "p90": 0.8120805621147156,
        "p99": 0.8630806803703308
      }
    }
  },
  "HAS_PATH_AND_QUERY": {
    "routing": {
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
    "feature_distributions": {
      "url_length": {
        "mean": 152.15632183908045,
        "p10": 65.4,
        "p25": 85.5,
        "median": 129.0,
        "p75": 160.0,
        "p90": 306.0000000000001,
        "p99": 417.6399999999999
      },
      "hostname_length": {
        "mean": 26.422988505747128,
        "p10": 18.0,
        "p25": 20.0,
        "median": 26.0,
        "p75": 29.5,
        "p90": 38.0,
        "p99": 41.0
      },
      "path_length": {
        "mean": 28.298850574712645,
        "p10": 10.0,
        "p25": 18.0,
        "median": 24.0,
        "p75": 38.0,
        "p90": 49.0,
        "p99": 86.65999999999997
      },
      "query_length": {
        "mean": 88.59080459770115,
        "p10": 7.0,
        "p25": 20.5,
        "median": 53.0,
        "p75": 106.0,
        "p90": 246.60000000000002,
        "p99": 361.6399999999999
      },
      "dot_count": {
        "mean": 4.158620689655172,
        "p10": 2.0,
        "p25": 2.0,
        "median": 4.0,
        "p75": 6.0,
        "p90": 7.0,
        "p99": 11.0
      },
      "hyphen_count": {
        "mean": 1.8735632183908046,
        "p10": 0.0,
        "p25": 0.0,
        "median": 1.0,
        "p75": 1.0,
        "p90": 4.600000000000023,
        "p99": 21.0
      },
      "underscore_count": {
        "mean": 0.5724137931034483,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 1.0,
        "p90": 1.0,
        "p99": 7.0
      },
      "path_slash_count": {
        "mean": 2.664367816091954,
        "p10": 2.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 4.0,
        "p90": 4.0,
        "p99": 7.0
      },
      "digit_count": {
        "mean": 16.28045977011494,
        "p10": 1.0,
        "p25": 6.0,
        "median": 14.0,
        "p75": 23.0,
        "p90": 34.0,
        "p99": 57.0
      },
      "at_count": {
        "mean": 0.009195402298850575,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.0
      },
      "question_count": {
        "mean": 1.0505747126436782,
        "p10": 1.0,
        "p25": 1.0,
        "median": 1.0,
        "p75": 1.0,
        "p90": 1.0,
        "p99": 2.0
      },
      "equals_count": {
        "mean": 4.2988505747126435,
        "p10": 1.0,
        "p25": 1.0,
        "median": 2.0,
        "p75": 3.0,
        "p90": 17.0,
        "p99": 18.0
      },
      "ampersand_count": {
        "mean": 3.2873563218390807,
        "p10": 0.0,
        "p25": 0.0,
        "median": 1.0,
        "p75": 2.0,
        "p90": 16.0,
        "p99": 16.0
      },
      "percent_count": {
        "mean": 3.110344827586207,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 4.0,
        "p90": 12.0,
        "p99": 30.659999999999968
      },
      "digit_ratio": {
        "mean": 0.11743472034389946,
        "p10": 0.013990461267530925,
        "p25": 0.05128205195069313,
        "median": 0.10743801295757294,
        "p75": 0.15657376497983932,
        "p90": 0.25870130658149726,
        "p99": 0.3205128312110901
      },
      "special_char_ratio": {
        "mean": 0.1544931164246866,
        "p10": 0.09090909361839294,
        "p25": 0.11811023950576782,
        "median": 0.1538461595773697,
        "p75": 0.18232614547014236,
        "p90": 0.2142857164144516,
        "p99": 0.25701544940471627
      },
      "path_depth": {
        "mean": 2.6390804597701147,
        "p10": 1.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 4.0,
        "p90": 4.0,
        "p99": 7.0
      },
      "query_parameter_count": {
        "mean": 4.287356321839081,
        "p10": 1.0,
        "p25": 1.0,
        "median": 2.0,
        "p75": 3.0,
        "p90": 17.0,
        "p99": 17.0
      },
      "url_entropy": {
        "mean": 4.84097366661861,
        "p10": 4.418591594696045,
        "p25": 4.627993822097778,
        "median": 4.804692268371582,
        "p75": 4.967427492141724,
        "p90": 5.495384883880615,
        "p99": 5.618603448867797
      },
      "hostname_entropy": {
        "mean": 3.7567734060616327,
        "p10": 3.419381856918335,
        "p25": 3.4978935718536377,
        "median": 3.757925510406494,
        "p75": 3.879085063934326,
        "p90": 4.211260795593262,
        "p99": 4.351823329925537
      },
      "max_token_length": {
        "mean": 18.935632183908044,
        "p10": 10.0,
        "p25": 13.0,
        "median": 16.0,
        "p75": 22.0,
        "p90": 39.0,
        "p99": 39.0
      },
      "average_token_length": {
        "mean": 5.941460104098265,
        "p10": 3.9066667556762695,
        "p25": 4.7675940990448,
        "median": 5.190476417541504,
        "p75": 7.394444465637207,
        "p90": 9.166666984558105,
        "p99": 10.090909004211426
      },
      "uses_http_not_https": {
        "mean": 0.20919540229885059,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 1.0,
        "p99": 1.0
      },
      "suspicious_token_count": {
        "mean": 0.022988505747126436,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 1.0
      },
      "suspicious_token_ratio": {
        "mean": 0.0011653572899000398,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 0.0,
        "p90": 0.0,
        "p99": 0.05000000074505806
      },
      "repeated_character_run_max": {
        "mean": 2.32183908045977,
        "p10": 2.0,
        "p25": 2.0,
        "median": 2.0,
        "p75": 3.0,
        "p90": 3.0,
        "p99": 3.0
      },
      "encoded_character_count": {
        "mean": 3.110344827586207,
        "p10": 0.0,
        "p25": 0.0,
        "median": 0.0,
        "p75": 4.0,
        "p90": 12.0,
        "p99": 30.659999999999968
      },
      "hostname_to_url_length_ratio": {
        "mean": 0.23295387367064926,
        "p10": 0.07646459639072418,
        "p25": 0.13004029542207718,
        "median": 0.24836601316928864,
        "p75": 0.310194730758667,
        "p90": 0.40347825884819044,
        "p99": 0.5321226620674131
      },
      "path_to_url_length_ratio": {
        "mean": 0.2325787116826951,
        "p10": 0.06837940961122513,
        "p25": 0.09568110853433609,
        "median": 0.21153846383094788,
        "p75": 0.3798449635505676,
        "p90": 0.42749153375625626,
        "p99": 0.6071428656578064
      },
      "query_to_url_length_ratio": {
        "mean": 0.45663708611123865,
        "p10": 0.10524296611547473,
        "p25": 0.2786885201931,
        "median": 0.41085270047187805,
        "p75": 0.6515586674213409,
        "p90": 0.8145695328712463,
        "p99": 0.8630806803703308
      }
    }
  }
}
```

Subgroups overlap: HAS_PATH_AND_QUERY is the intersection of HAS_PATH/HAS_QUERY. ROOT_LIKE has neither meaningful path nor query after frozen normalization.

## Benign TRAIN coverage and OOD

```json
{
  "coverage": {
    "PHIUSIIL_BENIGN_TRAIN": {
      "count": 94367,
      "has_path": 0,
      "has_query": 0,
      "has_path_and_query": 0,
      "root_like": 94367,
      "path_rate": 0.0,
      "query_rate": 0.0,
      "path_length_buckets": {
        "0": 94367,
        "1-10": 0,
        "11-30": 0,
        "31-60": 0,
        "61-120": 0,
        ">120": 0
      },
      "query_length_buckets": {
        "0": 94367,
        "1-20": 0,
        "21-50": 0,
        "51-100": 0,
        ">100": 0
      },
      "path_depth_buckets": {
        "0": 94367,
        "1": 0,
        "2": 0,
        "3-4": 0,
        ">=5": 0
      }
    },
    "TRANCO_PROXY_TRAIN": {
      "count": 69260,
      "has_path": 0,
      "has_query": 0,
      "has_path_and_query": 0,
      "root_like": 69260,
      "path_rate": 0.0,
      "query_rate": 0.0,
      "path_length_buckets": {
        "0": 69260,
        "1-10": 0,
        "11-30": 0,
        "31-60": 0,
        "61-120": 0,
        ">120": 0
      },
      "query_length_buckets": {
        "0": 69260,
        "1-20": 0,
        "21-50": 0,
        "51-100": 0,
        ">100": 0
      },
      "path_depth_buckets": {
        "0": 69260,
        "1": 0,
        "2": 0,
        "3-4": 0,
        ">=5": 0
      }
    },
    "POOLED_UNIQUE_BENIGN_TRAIN": {
      "count": 163621,
      "has_path": 0,
      "has_query": 0,
      "has_path_and_query": 0,
      "root_like": 163621,
      "path_rate": 0.0,
      "query_rate": 0.0,
      "path_length_buckets": {
        "0": 163621,
        "1-10": 0,
        "11-30": 0,
        "31-60": 0,
        "61-120": 0,
        ">120": 0
      },
      "query_length_buckets": {
        "0": 163621,
        "1-20": 0,
        "21-50": 0,
        "51-100": 0,
        ">100": 0
      },
      "path_depth_buckets": {
        "0": 163621,
        "1": 0,
        "2": 0,
        "3-4": 0,
        ">=5": 0
      }
    },
    "COMMONCRAWL": {
      "count": 4464,
      "has_path": 4278,
      "has_query": 491,
      "has_path_and_query": 435,
      "root_like": 130,
      "path_rate": 0.9583333333333334,
      "query_rate": 0.1099910394265233,
      "path_length_buckets": {
        "0": 186,
        "1-10": 254,
        "11-30": 2475,
        "31-60": 1112,
        "61-120": 402,
        ">120": 35
      },
      "query_length_buckets": {
        "0": 3973,
        "1-20": 132,
        "21-50": 110,
        "51-100": 134,
        ">100": 115
      },
      "path_depth_buckets": {
        "0": 186,
        "1": 1037,
        "2": 1665,
        "3-4": 1089,
        ">=5": 487
      }
    }
  },
  "ood": {
    "feature_ranges": [
      {
        "feature": "url_length",
        "train_benign_p01": 14.0,
        "train_benign_p99": 39.0,
        "commoncrawl_outside_percentage": 92.02508960573476
      },
      {
        "feature": "hostname_length",
        "train_benign_p01": 6.0,
        "train_benign_p99": 31.0,
        "commoncrawl_outside_percentage": 19.35483870967742
      },
      {
        "feature": "path_length",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 95.83333333333334
      },
      {
        "feature": "query_length",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 10.99910394265233
      },
      {
        "feature": "dot_count",
        "train_benign_p01": 1.0,
        "train_benign_p99": 3.0,
        "commoncrawl_outside_percentage": 17.85394265232975
      },
      {
        "feature": "hyphen_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 1.0,
        "commoncrawl_outside_percentage": 38.08243727598566
      },
      {
        "feature": "underscore_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 14.045698924731182
      },
      {
        "feature": "path_slash_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 95.83333333333334
      },
      {
        "feature": "digit_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 3.0,
        "commoncrawl_outside_percentage": 71.39336917562724
      },
      {
        "feature": "at_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 0.08960573476702509
      },
      {
        "feature": "question_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 10.99910394265233
      },
      {
        "feature": "equals_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 11.223118279569892
      },
      {
        "feature": "ampersand_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 6.474014336917562
      },
      {
        "feature": "percent_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 4.793906810035843
      },
      {
        "feature": "digit_ratio",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.23076923191547394,
        "commoncrawl_outside_percentage": 31.54121863799283
      },
      {
        "feature": "special_char_ratio",
        "train_benign_p01": 0.05000000074505806,
        "train_benign_p99": 0.2222222238779068,
        "commoncrawl_outside_percentage": 1.0752688172043012
      },
      {
        "feature": "path_depth",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 95.83333333333334
      },
      {
        "feature": "query_parameter_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 10.99910394265233
      },
      {
        "feature": "url_entropy",
        "train_benign_p01": 2.321928024291992,
        "train_benign_p99": 3.9377520084381104,
        "commoncrawl_outside_percentage": 91.75627240143369
      },
      {
        "feature": "hostname_entropy",
        "train_benign_p01": 2.321928024291992,
        "train_benign_p99": 3.9377520084381104,
        "commoncrawl_outside_percentage": 30.869175627240143
      },
      {
        "feature": "max_token_length",
        "train_benign_p01": 3.0,
        "train_benign_p99": 22.0,
        "commoncrawl_outside_percentage": 5.219534050179211
      },
      {
        "feature": "average_token_length",
        "train_benign_p01": 2.5,
        "train_benign_p99": 10.0,
        "commoncrawl_outside_percentage": 2.956989247311828
      },
      {
        "feature": "uses_http_not_https",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 24.596774193548388
      },
      {
        "feature": "suspicious_token_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 1.5232974910394266
      },
      {
        "feature": "suspicious_token_ratio",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 1.5232974910394266
      },
      {
        "feature": "repeated_character_run_max",
        "train_benign_p01": 1.0,
        "train_benign_p99": 3.0,
        "commoncrawl_outside_percentage": 4.816308243727598
      },
      {
        "feature": "encoded_character_count",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 4.793906810035843
      },
      {
        "feature": "hostname_to_url_length_ratio",
        "train_benign_p01": 0.4285714328289032,
        "train_benign_p99": 0.7948718070983887,
        "commoncrawl_outside_percentage": 56.115591397849464
      },
      {
        "feature": "path_to_url_length_ratio",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 95.83333333333334
      },
      {
        "feature": "query_to_url_length_ratio",
        "train_benign_p01": 0.0,
        "train_benign_p99": 0.0,
        "commoncrawl_outside_percentage": 10.99910394265233
      }
    ],
    "row_ood_count_buckets": {
      "0": 29,
      "1-2": 40,
      "3-5": 208,
      "6-10": 2922,
      ">10": 1265
    },
    "diagnostic_only": true,
    "constant_range_policy": "Any different value outside a degenerate [p01,p99] range counts as OOD."
  }
}
```

TRAIN benign summaries use unique rows pooled, plus source memberships separately; no phishing features were inspected for this training-coverage audit. Central p01–p99 ranges are descriptive, not an OOD detector.

## Frozen suspicious-token audit

```json
{
  "vocabulary_url_counts": {
    "login": 8,
    "signin": 0,
    "verify": 0,
    "verification": 0,
    "secure": 0,
    "account": 0,
    "update": 3,
    "confirm": 0,
    "password": 3,
    "credential": 0,
    "billing": 0,
    "wallet": 2,
    "recover": 0,
    "authentication": 0,
    "auth": 18,
    "support": 15,
    "bank": 0,
    "payment": 0,
    "unlock": 0,
    "suspended": 1,
    "limited": 4,
    "security": 11,
    "webscr": 0,
    "bonus": 2,
    "gift": 3,
    "prize": 0
  },
  "occurrence_counts": {
    "login": 8,
    "signin": 0,
    "verify": 0,
    "verification": 0,
    "secure": 0,
    "account": 0,
    "update": 3,
    "confirm": 0,
    "password": 3,
    "credential": 0,
    "billing": 0,
    "wallet": 2,
    "recover": 0,
    "authentication": 0,
    "auth": 18,
    "support": 15,
    "bank": 0,
    "payment": 0,
    "unlock": 0,
    "suspended": 1,
    "limited": 4,
    "security": 11,
    "webscr": 0,
    "bonus": 2,
    "gift": 3,
    "prize": 0
  },
  "urls_with_any_suspicious_token": 68,
  "suspicious_count_distribution": {
    "1": 66,
    "0": 4396,
    "2": 2
  }
}
```

## Counterfactual contribution neutralization

```json
{
  "method": "Replace only specified feature contribution by frozen coefficient times standardized TRAIN-benign feature median. Intercept and all other contributions remain frozen. Correlated features may become inconsistent; diagnostic sensitivity, not valid alternate URLs or causal effects.",
  "single": [
    {
      "feature": "path_to_url_length_ratio",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9867831541218638,
      "escalation_rate": 0.9921594982078853,
      "HIGH_count": 4405,
      "escalation_count": 4429
    },
    {
      "feature": "digit_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9881272401433692,
      "escalation_rate": 0.9952956989247311,
      "HIGH_count": 4411,
      "escalation_count": 4443
    },
    {
      "feature": "hostname_length",
      "training_benign_median": 16.0,
      "HIGH_rate": 0.9923835125448028,
      "escalation_rate": 0.9975358422939068,
      "HIGH_count": 4430,
      "escalation_count": 4453
    },
    {
      "feature": "repeated_character_run_max",
      "training_benign_median": 3.0,
      "HIGH_rate": 0.9950716845878136,
      "escalation_rate": 0.9986559139784946,
      "HIGH_count": 4442,
      "escalation_count": 4458
    },
    {
      "feature": "hostname_to_url_length_ratio",
      "training_benign_median": 0.6666666865348816,
      "HIGH_rate": 0.9966397849462365,
      "escalation_rate": 0.9997759856630825,
      "HIGH_count": 4449,
      "escalation_count": 4463
    },
    {
      "feature": "url_length",
      "training_benign_median": 24.0,
      "HIGH_rate": 0.9977598566308243,
      "escalation_rate": 0.9991039426523297,
      "HIGH_count": 4454,
      "escalation_count": 4460
    },
    {
      "feature": "max_token_length",
      "training_benign_median": 9.0,
      "HIGH_rate": 0.9982078853046595,
      "escalation_rate": 0.9997759856630825,
      "HIGH_count": 4456,
      "escalation_count": 4463
    },
    {
      "feature": "path_length",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9984318996415771,
      "escalation_rate": 1.0,
      "HIGH_count": 4457,
      "escalation_count": 4464
    },
    {
      "feature": "uses_http_not_https",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9984318996415771,
      "escalation_rate": 1.0,
      "HIGH_count": 4457,
      "escalation_count": 4464
    },
    {
      "feature": "special_char_ratio",
      "training_benign_median": 0.10526315867900848,
      "HIGH_rate": 0.9986559139784946,
      "escalation_rate": 1.0,
      "HIGH_count": 4458,
      "escalation_count": 4464
    },
    {
      "feature": "query_to_url_length_ratio",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9988799283154122,
      "escalation_rate": 0.9997759856630825,
      "HIGH_count": 4459,
      "escalation_count": 4463
    },
    {
      "feature": "query_length",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "dot_count",
      "training_benign_median": 2.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "hyphen_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "underscore_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "path_slash_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "at_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "question_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "equals_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "ampersand_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "percent_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "path_depth",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "query_parameter_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "url_entropy",
      "training_benign_median": 3.3232314586639404,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "hostname_entropy",
      "training_benign_median": 3.3232314586639404,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "average_token_length",
      "training_benign_median": 5.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "suspicious_token_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "suspicious_token_ratio",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "encoded_character_count",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460,
      "escalation_count": 4464
    },
    {
      "feature": "digit_ratio",
      "training_benign_median": 0.0,
      "HIGH_rate": 0.9995519713261649,
      "escalation_rate": 1.0,
      "HIGH_count": 4462,
      "escalation_count": 4464
    }
  ],
  "groups": [
    {
      "group": "LENGTH",
      "features": [
        "url_length",
        "hostname_length",
        "path_length",
        "query_length"
      ],
      "HIGH_rate": 0.9473566308243727,
      "escalation_rate": 0.9780465949820788,
      "HIGH_count": 4229
    },
    {
      "group": "SECURITY_LEXICAL",
      "features": [
        "suspicious_token_count",
        "suspicious_token_ratio",
        "uses_http_not_https",
        "repeated_character_run_max"
      ],
      "HIGH_rate": 0.9910394265232975,
      "escalation_rate": 0.9975358422939068,
      "HIGH_count": 4424
    },
    {
      "group": "RATIOS",
      "features": [
        "digit_ratio",
        "special_char_ratio",
        "hostname_to_url_length_ratio",
        "path_to_url_length_ratio",
        "query_to_url_length_ratio"
      ],
      "HIGH_rate": 0.9961917562724014,
      "escalation_rate": 0.9986559139784946,
      "HIGH_count": 4447
    },
    {
      "group": "TOKEN_LENGTH",
      "features": [
        "max_token_length",
        "average_token_length"
      ],
      "HIGH_rate": 0.9982078853046595,
      "escalation_rate": 0.9997759856630825,
      "HIGH_count": 4456
    },
    {
      "group": "ENTROPY",
      "features": [
        "url_entropy",
        "hostname_entropy"
      ],
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 0.9997759856630825,
      "HIGH_count": 4460
    },
    {
      "group": "PATH_QUERY_STRUCTURE",
      "features": [
        "path_depth",
        "query_parameter_count",
        "encoded_character_count"
      ],
      "HIGH_rate": 0.9991039426523297,
      "escalation_rate": 1.0,
      "HIGH_count": 4460
    }
  ]
}
```

## Preservation and limits

All 138 historical files/model/schema/metadata/reports/saved predictions and frozen extractor/normalizer inputs remained byte-identical. SHA checks are in `v4_fresh_benign_failure_audit.json`. The benchmark contains 4,464 URLs clustered in 405 domains and has been observed; it cannot be reused as pristine external confirmation. No URL was fetched, resolved, or browsed. Counterfactuals are arithmetic diagnostics only and no altered model was saved.

## Root-cause decision

Primary: **LEGITIMATE_DEEP_LINK_UNDERREPRESENTATION**. Both development benign sources contain zero paths and queries in TRAIN, so these source/collection conventions coincide with the benign label. The deployed linear decision treats multiple ordinary deep-link features as strong phishing evidence. Mean path-ratio contribution is +12.337 log-odds, digit count +9.024, depth +7.811, and path slashes +7.547; median total logit is 43.643. Sigmoid saturation explains the near-one scores.

This is broader than one token or one feature. Removing one frozen contribution is insufficient, and the requested LENGTH group still leaves 94.736% HIGH. Root-like Common Crawl rows also fail (126/130 HIGH), so benign source/host lexical coverage is a second limitation. Length/entropy distributions shift sharply, but entropy contributes only about +0.268 log-odds on average and is not a leading driver. Suspicious-token matches affect 68 rows, not the 4,396 token-free errors.

```json
{
  "primary": "LEGITIMATE_DEEP_LINK_UNDERREPRESENTATION",
  "secondary": [
    "PATH_QUERY_COMPLEXITY_CONFOUNDED_WITH_PHISHING",
    "SOURCE_SPECIFIC_LEXICAL_SIGNAL",
    "LENGTH_ENTROPY_SOURCE_SHIFT"
  ],
  "not_supported_as_primary": "SUSPICIOUS_TOKEN_FALSE_SIGNAL",
  "evidence": {
    "training_benign_path_query_counts": "0 paths and 0 queries among 163,621 unique benign TRAIN rows; both source strata have zero.",
    "commoncrawl_path_query_counts": "4,278 paths; 491 queries; 435 path+query out of 4,464.",
    "path_ratio_mean_log_odds_contribution": 12.337404527645514,
    "digit_count_mean_log_odds_contribution": 9.023945805263033,
    "path_depth_mean_log_odds_contribution": 7.811458298719691,
    "path_slash_count_mean_log_odds_contribution": 7.546506256152187,
    "median_total_logit": 43.64326800608443,
    "root_like_high": "126/130 (96.9231%): missing deep-link coverage does not alone explain every error.",
    "root_like_shift": "Common Crawl root-like median hostname length 27.5 and digit count 3; all-root TRAIN benign pooled p99 digit_count=3. Source/host lexical extrapolation is associated with errors as well.",
    "length_shift": "Common Crawl mean URL length 73.991 vs Phi benign 27.275 / Tranco proxy 20.544; mean URL-length logit contribution +5.278.",
    "entropy_qualification": "Entropy is strongly shifted (SMD 3.122 / 3.638), but mean entropy contributions total only +0.268. ENTROPY neutralization retains 99.9104% HIGH. Thus entropy is a shift marker, not a leading logit driver.",
    "counterfactuals": "Best single path-ratio neutralization retains 98.6783% HIGH; best requested group LENGTH retains 94.7357% HIGH. Multiple correlated signals accumulate; no isolated feature explains/repairs the failure.",
    "token_qualification": "Only 68/4464 URLs contain a frozen suspicious token; 4396 with none also escalate. Vocabulary is not the primary failure mechanism.",
    "ood": "4187/4464 (93.7948%) exceed training-benign central ranges on at least 6 features; 29 have no such univariate OOD flags but still escalate."
  },
  "causal_limit": "Observed associations and frozen linear sensitivities support coverage/confounding diagnoses; median replacements are generally off the valid URL manifold and do not establish independent causal effects."
}
```

## V5 data requirements — no V5 built

```json
{
  "build_v5_now": false,
  "features_apparently_usable": "PLAUSIBLE_NOT_ESTABLISHED; no evidence requiring a new model family. Validate after representative real data, without declaring the current features sufficient.",
  "fundamentally_unsafe_features": "No URL-only feature is shown intrinsically unusable. Structure/length/digit/HTTP/vocabulary presence are not standalone phishing evidence. Current learned effects are unsafe for deployment.",
  "flagged_for_review": [
    "path_to_url_length_ratio",
    "digit_count",
    "path_depth",
    "path_slash_count",
    "url_length",
    "hostname_length",
    "path_length",
    "query_length",
    "query_to_url_length_ratio",
    "query_parameter_count",
    "uses_http_not_https",
    "repeated_character_run_max",
    "url_entropy",
    "hostname_entropy"
  ],
  "underrepresented_structures": [
    "All nonempty legitimate paths and queries",
    "Path lengths 1-10,11-30,31-60,61-120,>120",
    "Path depth 1,2,3-4,>=5",
    "Query lengths 1-20,21-50,51-100,>100; repeated/multiple parameters",
    "Legitimate IDs/digits, encoded paths/queries, long article/document/product/search/authentication links",
    "HTTP and HTTPS legitimate sites; roots without www; varied subdomains/host lengths"
  ],
  "approximate_additional_real_deep_link_rows": {
    "minimum_planning_goal_25_percent_benign_mix": 54540,
    "50_percent_mix_goal": 163621,
    "formula": "If all existing N root-like benign rows remain, D/(N+D)=target, so D=N*target/(1-target). Approximately 55k\u2013165k additional genuine benign deep links for 25\u201350% coverage. Planning targets, not statistically proven sample requirements or guarantees."
  },
  "approximate_domains": ">=10,000 additional registered domains; cap per-domain concentration; not thousands of duplicates from a few hosts.",
  "sources": ">=3 independently collected/curated legitimate deep-link sources; multiple collection windows and web categories; preserve raw URLs and verify label provenance.",
  "query_coverage_planning_goal": "Ensure >=10k real query-bearing URLs spanning all query-length/path+query buckets, nested within broader collection. Target >=10% query-bearing coverage in final benign TRAIN; plan source/structure quotas before evaluation.",
  "protocol": "Observed Common Crawl may support a separately authorized future development task but is no longer untouched external validation. Reserve new domain-disjoint, temporally/source-independent evaluation before any V5 selection. Keep class/source attribution and domain overlap auditing; do not convert legitimate paths to roots.",
  "multi_source_legitimate_deep_link_training_required": true,
  "current_task_changes": "None; V4 remains frozen failed external. No data was trained on."
}
```

The data quantities are planning heuristics tied to explicit mixture fractions, not promises that those counts will pass gates. The existing 30-feature space may remain useful after coverage repair, but this audit cannot establish that without a separately authorized training/evaluation task. No feature removal, vocabulary change or alternative model family is prescribed.
