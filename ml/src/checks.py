"""Run only pipeline unit tests and persist their real result census (no training)."""
import hashlib
import json
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    suite = unittest.defaultTestLoader.discover(str(root / "tests"))
    started = time.perf_counter()
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    digest = hashlib.sha256()
    for path in sorted([*(root / "src").glob("*.py"), *(root / "tests").glob("*.py")]):
        digest.update(str(path.relative_to(root)).encode())
        digest.update(path.read_bytes())
    census = {"status": "PASS" if result.wasSuccessful() else "FAIL", "tests_run": result.testsRun,
              "failures": len(result.failures), "errors": len(result.errors), "skipped": len(result.skipped),
              "elapsed_seconds": time.perf_counter() - started,
              "executed_at_utc": datetime.now(timezone.utc).isoformat(),
              "source_tree_sha256": digest.hexdigest(), "command": "python -m ml.src.checks",
              "training_performed": False, "real_model_evaluation_performed": False,
              "real_model_onnx_parity_performed": False,
              "scope": "Feature/normalization, cleaning, splits, metrics, thresholds, guards, and in-memory mathematical ONNX fixtures only"}
    (root / "reports").mkdir(parents=True, exist_ok=True)
    (root / "reports" / "pipeline_test_results.json").write_text(json.dumps(census, indent=2) + "\n", encoding="utf-8")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
