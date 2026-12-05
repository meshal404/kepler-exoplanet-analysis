# Data source and license

## Source

| Item | Details |
|---|---|
| Dataset | Kepler Exoplanet Search Results |
| File used | `cumulative.csv` (saved as `data/cumulative.csv`) |
| Kaggle page | https://www.kaggle.com/datasets/nasa/kepler-exoplanet-search-results |
| Publisher on Kaggle | NASA (Kaggle account `nasa`), uploaded by Aleksey Bilogur |
| Original source | NASA Exoplanet Archive, Kepler Objects of Interest (KOI) Cumulative Table, operated by Caltech/IPAC for NASA. https://exoplanetarchive.ipac.caltech.edu (DOI: 10.26133/NEA4) |
| Kaggle version | Version 2, last updated 10 October 2017 |
| Download date | [fill in: date the team downloaded the file] |
| License checked on | 5 December 2026 |
| Size of the file | 9,564 rows × 50 columns |

## License and reuse terms

- **License: CC0 1.0 Public Domain** (as shown on the Kaggle dataset page). CC0 means the data has no copyright restrictions: it can be copied, changed and shared, even without permission.
- Kaggle says the data was published as-is by NASA. The original table comes from NASA, and NASA data is generally a U.S. Government work (not under copyright).
- **Redistribution is allowed**, so we include the raw file (`data/cumulative.csv`) and the cleaned file (`outputs/cleaned_data.csv`) in our submission.
- Attribution is not legally required under CC0, but we still cite the source. The NASA Exoplanet Archive asks users to include this acknowledgment:

  > This research has made use of the NASA Exoplanet Archive, which is operated by the California Institute of Technology, under contract with the National Aeronautics and Space Administration under the Exoplanet Exploration Program.

- The data has no personal information. Each row describes a star signal, not a person.

## What one row represents

One row is one **Kepler Object of Interest (KOI)**: a single periodic dip in a star's brightness found by the Kepler space telescope. A star can have more than one KOI (for example K00752.01 and K00752.02).

## Attributes we use

| Column | Meaning | Unit |
|---|---|---|
| `kepoi_name` | KOI name (ID of the signal) | text ID |
| `koi_disposition` | Archive label: CONFIRMED, CANDIDATE or FALSE POSITIVE | category |
| `koi_tce_delivname` | Kepler data release that produced the row | category |
| `koi_period` | Orbital period (time for one orbit) | days |
| `koi_duration` | Transit duration (how long the star is dimmed) | hours |
| `koi_depth` | Transit depth (how much starlight is blocked) | ppm (parts per million) |
| `koi_model_snr` | Transit signal-to-noise ratio (signal strength) | ratio, no unit |
| `koi_impact` | Impact parameter (0 = crosses star centre, about 1 = star edge) | fraction of star radius |
| `koi_prad` | Planet radius | Earth radii |
| `koi_teq` | Planet equilibrium temperature | Kelvin |
| `koi_insol` | Insolation flux (starlight the planet receives) | Earth flux (Earth = 1) |
| `koi_steff` | Star effective temperature | Kelvin |
| `koi_slogg` | Star surface gravity | log10(cm/s²) |
| `koi_srad` | Star radius | Solar radii |
| `koi_kepmag` | Star brightness in the Kepler band | magnitude |

The other 35 columns are not used. `koi_score` and the `koi_fpflag_*` columns are left out on purpose, because they come from the same vetting process that made the labels (circularity).

## Data dictionary

Full column descriptions: NASA Exoplanet Archive, KOI table column definitions:
https://exoplanetarchive.ipac.caltech.edu/docs/API_kepcandidate_columns.html
