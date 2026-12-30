# Source provenance and scope
Source was a private author-supplied chart-quality-checker demo, reviewed without accessing clinical systems or modifying the originals. Source hashes:
- chart_check.py f6e17119dc51e3bed19e37d8942142ae8fc6313b8eb9aba8ec1eeb4373e4c891
- generate_synthetic.py fd38fbcb4b3877d5e83de7a79f048d2c73296f232abfdcf1ec12c3d11f1914a4
- test_chart_check.py 40c1e798a11b3f3718877658a6dd68b61c54af34361b49cb43adf08127737870
- synthetic_charts.json 0c2796930acf3b9c266b188c8e912baab71517c009a7f14afcee72084d7bcaaf

The original v1 CLI, generator and tests ran in a temporary local copy; 13 tests passed and three regenerated JSON files matched. The original source, decisions and modified charts are not included. V2 adapts the original generator and rule functions, removing all suggested replacement fields and the edit mechanism; introduces deterministic provenance gating, receipt CLI and regression tests. The data and examples here are regenerated v2 synthetic examples, not clinical material. The rule unit tests adapt the v1 tests. Source authorship must be confirmed before distribution; no license was supplied. No third-party dependencies.

Release update: the owner reports Grok Bot-assisted baseline development and explicitly authorized MIT for the project-owned code listed in LICENSE-SCOPE.md. The v2 adaptation and release checks were AI-assisted under the owner’s direction. The historic source hashes above remain unchanged.
