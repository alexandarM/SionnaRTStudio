# Testing and Validation

SionnaRTStudio uses two complementary validation layers:

1. **Automated tests** validate backend logic and selected frontend/runtime utilities.
2. **Manual acceptance procedures** validate end-to-end behavior in a browser or Google Colab runtime, including GPU-dependent Sionna RT/PHY workflows.

## Automated checks

From the repository root:

```bash
python -m compileall -q backend
python -m pytest -q backend/tests
bash -n setup.sh
bash -n run.sh
bash -n scripts/runtime-env.sh
npm ci
npm run lint
npm run build
```

Some focused TypeScript/Node checks are available through `package.json` scripts, including OSM parser, georeference, measurement overlay, panel lifecycle, and preview/LOD checks. Run the relevant script after installing frontend dependencies.

## Manual acceptance procedures

The per-feature manual Colab acceptance procedures (`docs/testing/colab/`) were removed on
2026-11-30. They were written for the former notebook launchers and are kept in the git
history. Validation now relies on the automated suites above: `backend/tests` (run on a
GPU runtime with `./studio.sh --colab`) and the `check:*` scripts.

## Privacy and test data policy

No private field-measurement dataset, GPS track, route map, exact field coordinate range, or site/transmitter inventory is intentionally included in this repository. Test fixtures use synthetic values. Use synthetic, public, or anonymized data when reproducing acceptance tests.

Before opening a public issue or pull request, inspect screenshots, logs, CSVs, notebook outputs, and example configurations. Remove exact coordinates, route geometry, timestamps that reveal a private field campaign, device identifiers (such as IMEI/IMSI), and non-public radio/transmitter identifiers. Do not commit raw modem exports, GPS tracks, unredacted georeferenced CSV files, or private base-station inventory spreadsheets.

Expected row/marker counts and coordinate bounds are dataset-dependent. Acceptance procedures therefore verify invariants and consistency with the currently loaded dataset rather than publishing private reference counts.

## Reporting results

For each acceptance procedure, record:

- commit hash and application version;
- Colab runtime type and relevant Python/Node/Sionna/Mitsuba versions;
- test step and pass/fail result;
- sanitized error messages and anonymized counts;
- whether GPU-dependent solver execution was performed.

Do not claim a live Colab/GPU acceptance test from a successful unit-test run alone.
