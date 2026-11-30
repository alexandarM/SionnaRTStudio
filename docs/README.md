# Documentation

Feature guides for SionnaRTStudio. Start with the project [README](../README.md); this page
maps each topic to its guide.

## Running

| Guide | Topic |
|---|---|
| [GOOGLE_COLAB_LAUNCHER.md](GOOGLE_COLAB_LAUNCHER.md) | Local frontend with Sionna RT on a Colab GPU (`studio.sh --colab`), and why the notebook launchers were removed |
| [testing/README.md](testing/README.md) | Automated test suites and the test-data privacy policy |

## Scene and city scale

| Guide | Topic |
|---|---|
| [CITY_SCALE_PREVIEW.md](CITY_SCALE_PREVIEW.md) | Progressive chunk loading and dynamic LOD for large OSM scenes |
| [PREVIEW_LOD_TOGGLE.md](PREVIEW_LOD_TOGGLE.md) | `LOD On` / `Full Detail` viewport toggle |
| [BASE_STATION_IMPORT.md](BASE_STATION_IMPORT.md) | Importing a base-station inventory (`.xlsx`, `.csv`, `.tsv`) |
| [BASE_STATION_BAND_SELECTION.md](BASE_STATION_BAND_SELECTION.md) | Choosing which frequency band to place in the scene |

Offline OSM import, the `sceneId` scene registry and building-height provenance are
described in the README (*Importing a downloaded OSM file*, *Validation against field measurements*).

## Radio coverage and channel

| Guide | Topic |
|---|---|
| [RADIO_COVERAGE_ANALYTICS.md](RADIO_COVERAGE_ANALYTICS.md) | Radio maps: RSS, path gain, SINR, coverage statistics |
| [ADVANCED_RADIO_COVERAGE_ANALYTICS.md](ADVANCED_RADIO_COVERAGE_ANALYTICS.md) | Sector analysis and dominant-interference matrix |
| [RADIO_MAP_PERFORMANCE.md](RADIO_MAP_PERFORMANCE.md) | Radio-map stage timing logs and how to read them |
| [CHANNEL_ANALYSIS_GUIDE.md](CHANNEL_ANALYSIS_GUIDE.md) | CIR/CFR channel analysis from radio-map cells |

## NR physical layer

| Guide | Topic |
|---|---|
| [NR_PHY_CONFIGURATION_GUIDE.md](NR_PHY_CONFIGURATION_GUIDE.md) | FR1 PUSCH link-level experiment over the ray-traced channel |
| [NR_ABSOLUTE_LINK_BUDGET_GUIDE.md](NR_ABSOLUTE_LINK_BUDGET_GUIDE.md) | Fine Eb/N0 sweep and absolute link-budget mode |

## Field measurements and validation

| Guide | Topic |
|---|---|
| [FIELD_MEASUREMENT_IMPORT_QC.md](FIELD_MEASUREMENT_IMPORT_QC.md) | Measurement CSV import and quality control |
| [GEOSPATIAL_ALIGNMENT_GUIDE.md](GEOSPATIAL_ALIGNMENT_GUIDE.md) | WGS84 → scene ENU alignment and scene envelope |
| [SPATIAL_ASSOCIATION_AND_GEOLOCATION.md](SPATIAL_ASSOCIATION_AND_GEOLOCATION.md) | Associating measurements with map cells and transmitters |
| [RADIO_IDENTITY_AND_TX_MATCHING_GUIDE.md](RADIO_IDENTITY_AND_TX_MATCHING_GUIDE.md) | Radio identity profiles and transmitter candidate matching |
| [MEASUREMENT_LOCATION_RAYTRACING.md](MEASUREMENT_LOCATION_RAYTRACING.md) | Ray tracing at measured locations, including the RSRP-equivalent model |
| [FIELD_MEASUREMENT_3D_OVERLAY.md](FIELD_MEASUREMENT_3D_OVERLAY.md) | Measurement points in the 3D scene |

## Reproducibility and exports

| Guide | Topic |
|---|---|
| [EXPERIMENT_MANAGEMENT.md](EXPERIMENT_MANAGEMENT.md) | Experiment history, presets, comparison and replay |
| [RF_CONFIGURATION_REPRODUCIBILITY.md](RF_CONFIGURATION_REPRODUCIBILITY.md) | RF configuration snapshots and fingerprints |
| [RESEARCH_EXPORTS.md](RESEARCH_EXPORTS.md) | Export formats (JSON, CSV, NPZ) |
| [RESEARCH_EXTENSIONS_E7_E10.md](RESEARCH_EXTENSIONS_E7_E10.md) | Validation, experiment comparison, provenance and ML-dataset APIs |

## Indoor scenes (experimental)

Built in phases; each guide documents one step.

| Guide | Topic |
|---|---|
| [INDOOR_SCENE_COORDINATES.md](INDOOR_SCENE_COORDINATES.md) | Phase 1: universal scene-coordinate adapter |
| [INDOOR_SCENE_IMPORT.md](INDOOR_SCENE_IMPORT.md) | Phase 2: Mitsuba XML/ZIP scene import and preview |
| [INDOOR_SCENE_MANAGEMENT.md](INDOOR_SCENE_MANAGEMENT.md) | Phase 3: persistent scene manager |
| [INDOOR_DEVICE_PLACEMENT.md](INDOOR_DEVICE_PLACEMENT.md) | Phase 4: TX/RX device placement |
| [INDOOR_ANTENNA_RF.md](INDOOR_ANTENNA_RF.md) | Phase 5: antenna and RF integration |
| [INDOOR_PATH_SOLVER.md](INDOOR_PATH_SOLVER.md) | Phase 6.3: indoor PathSolver |
| [INDOOR_LINK_MATRIX.md](INDOOR_LINK_MATRIX.md) | Phase 6.3.7: TX × RX link matrix |

## History

Per-feature release notes, fix notes and the manual Colab acceptance procedures were removed
on 2026-11-30. They remain in the git history; [CHANGELOG.md](../CHANGELOG.md) summarizes the changes.
