### PR checklist — Deploy & QA

Please check the boxes before requesting review / merging:

- [ ] Branch up-to-date with `main`/`master` and rebased if necessary
- [ ] All tests pass locally and in CI (`pytest -q`)
- [ ] README updated with any new usage or deployment notes
- [ ] `requirements.txt` updated if new runtime dependencies introduced
- [ ] If adding deploy changes, confirm one of the following:
  - [ ] App deploys successfully on Streamlit Community Cloud (link added to PR or README)
  - [ ] Dockerfile added and `docker build` succeeds locally
- [ ] If the change affects UX, include screenshots or short recording
- [ ] Label: `deploy` or `docs` where applicable

Notes:
- Use the PR description to mention any special environment vars or secrets required for deployment.
