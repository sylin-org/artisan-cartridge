# Bootstrap verification — 2026-12-13

The importer was tested against temporary local Git repositories using Git 2.47.3. The tested importer's Git blob SHA is 34f133c4450868e3b876a3e15c72e6acbd71a7c1 and the test script's SHA is 25995fab5354f63747d71d0001c332d46f22b268. Both match the committed files.

Command: `python -B -m unittest discover -s tests -p 'test_import_legacy.py' -v`

Five tests passed:
- Successful unrelated-history merge, identical binary content, both parents, preserved instructions, clean tree, idempotent rerun.
- Dirty working tree refused.
- Modified conflicting README refused.
- Incorrect pinned tree refused.
- Detached HEAD refused.

The live import of the 239-path legacy tree has **not** run. This environment cannot resolve github.com for command-line Git, and the GitHub connector rejected direct cross-repository tree/blob references. The legacy repository is unchanged. Actual Git fetch/merge, CAD reconstruction and CAD regression remain ACS-000. No fabrication or purchase activity.
