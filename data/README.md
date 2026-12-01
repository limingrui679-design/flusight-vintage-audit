# Data provenance and attribution

The CDC FluSight Forecast Hub publishes submitted weekly quantile forecasts and archived aggregate hospitalization observations. The compact inputs retain the original values, restrict the target to weekly new confirmed influenza hospital admissions, preserve leading-zero state FIPS codes and attach the reference date and model. The public repository records file identities and immutable source URLs in [sources.json](sources.json). Software in this repository is MIT licensed; the forecast teams publish their submissions under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| Material | Primary source and terms |
|---|---|
| FluSight baseline forecasts | [FluSight baseline team and contributors](https://github.com/cdcepi/FluSight-forecast-hub/blob/0d6fb61fb85ab367882cc6cb37f43c01a93294a3/model-metadata/FluSight-baseline.yml), CC BY 4.0 |
| FluSight ensemble forecasts | [FluSight ensemble team and contributors](https://github.com/cdcepi/FluSight-forecast-hub/blob/0d6fb61fb85ab367882cc6cb37f43c01a93294a3/model-metadata/FluSight-ensemble.yml), CC BY 4.0 |
| UMass-AR2 forecasts | [UMass-Amherst team and contributors](https://github.com/cdcepi/FluSight-forecast-hub/blob/0d6fb61fb85ab367882cc6cb37f43c01a93294a3/model-metadata/UMass-AR2.yml), CC BY 4.0 |
| Observed hospitalization counts and release dates | [Hub target archive and definition of as_of](https://github.com/cdcepi/FluSight-forecast-hub/blob/0d6fb61fb85ab367882cc6cb37f43c01a93294a3/target-data/README.md) · [CDC NHSN dataset](https://data.cdc.gov/Public-Health-Surveillance/Weekly-Hospital-Respiratory-Data-HRD-Metrics-by-Ju/mpgq-jmmr/about_data) |
| WIS definition | [Bracher, Ray, Gneiting and Reich, PLOS Computational Biology](https://doi.org/10.1371/journal.pcbi.1008618) |

`forecasts.csv.gz` is a filtered extract of the submissions available at each weekly cutoff. `vintages.csv.gz` retains every raw reporting vintage in the chosen state and target-week range, including duplicate values and conflicts. The source time series has git blob `089be2e647e3a28ca8e52363813824fb0709637c`. The study uses only observations from after 5 July 2025, when `as_of` indicates an actual release date. The hub typically captures the Wednesday release. Later official counts may appear on a different schedule.

The public results refer to historical forecast evaluation. An observation is a state-level count, and one target week may appear in several forecast issues. The source contains no individual patient records.
