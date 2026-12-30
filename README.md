# APS Record Quality — synthetic review demo
A small, deterministic Python demonstration of documentation-pattern flags and traceable manual review decisions. It does not use AI, assess clinical quality, prescribe, integrate with any EHR, process real clinical records, or edit charts. **Do not deploy clinically.** Status: independent source-preserving synthetic demonstration (not clinical software).

Six patterns: S empty subjective; O absence of focused exam text when person marked present; A missing primary code, narrow routine-code heuristic or code absent from assessment text; P narrow medicine/dose and requested-test string checks; R empty follow-up; L differing procedure code. A flag is a prompt to review the source; it is not a diagnosis, a clinical error or a proposed correction. Some appropriate records need no physical exam. Nor does a code appearing in text prove consistency.

Python 3.10+; standard library only. Run from project directory, using fresh output paths:
```sh
python generate_synthetic.py --out sample.json
python chart_check.py check sample.json --out findings.json
python chart_check.py receipt sample.json --findings examples/findings.json --decisions examples/decisions.json --out receipt.json
python -m unittest discover -s tests -v
```
The receipt is a simulated manual-review record, not an authenticated clinician signature. The input must exactly equal the deterministic generator output for seed and count, including types, uniqueness and field values, not just IDs marked synthetic. JSON duplicate keys rejected. Outputs use exclusive file creation; existing paths and symlinks are rejected. Reports bind decisions to canonical SHA-256, rule version, stable finding IDs and exact recalculation. No edit command is present, and no replacement chart content is generated. This protects local demonstration integrity but is not a cryptographic signature, access-control system, or protection from a malicious operator changing code and all artifacts together.

Baseline, historical v1: 40 synthetic encounters, 27 flags (S4/O4/A5/P4/R6/L4); four edits applied on illustrative approval, of which two primary-code changes introduced two new link flags. Recheck yielded 25. In v2: 40/27 same pattern counts; receipt leaves all data unchanged and rechecks all 27. No clinical validation, sensitivity/specificity or quality improvement claim. See provenance and the tests for evidence. The owner-supplied baseline was reported as Grok Bot-assisted. V2 changes and safety tests were developed with AI assistance under Acyr Jader Dias Correia’s direction. The owner authorized MIT for project-owned code listed in LICENSE-SCOPE.md; no proprietary EHR or other third-party code is included.
