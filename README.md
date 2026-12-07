# Walkability and Mental Health

> Analyzing how neighborhood walkability and housing affordability relate to mental health across U.S. census tracts

## Authors

- **Brody Smith** ([@Brodys1](https://github.com/Brodys1))

## Project Description

This research explores if there is a link between good walkability and good mental health. It investigates if this relationship is modified by housing affordability. Data from both the EPA National Walkability Index and CDC PLACES is combined at the census tract level. This is supplemented with Census ACS information on rent, rent burden, income and type of tenure. The project includes data cleaning, statistical analysis, static figures and an interactive dashboard.

## Key Findings

Based on 77,934 complete-case tracts:

- Raw walkability and mental distress are essentially uncorrelated (r = 0.003).
- After adjusting for income, rent burden, and renter share, higher walkability is associated with slightly lower mental distress (-0.44 points per SD). Income is the strongest correlate.
- Walkable tracts are much less likely to be affordable (7.8% vs. 21.2%).

These are cross-sectional associations, not causal effects. Full results are in `data/processed/statistical_tests.md`.

## Data Sources

- [CDC PLACES, census tract data, 2025 release](https://data.cdc.gov/d/yjkw-uj5s)
- [EPA Smart Location Database v3](https://www.epa.gov/smartgrowth/smart-location-mapping)
- [Census ACS 5-year estimates, 2020-2024](https://www.census.gov/data/developers/data-sets/acs-5year.html)
- [Census 2020-to-2010 tract relationship file](https://www2.census.gov/geo/docs/maps-data/data/rel2020/tract/tab20_tract20_tract10_natl.txt)

## Repository Structure

```
.
├── dashboard.html
├── data
│   ├── data_dictionary.md
│   ├── processed
│   └── raw
├── figures
├── requirements.txt
└── src
    ├── analyze_data.py
    ├── build_dashboard.py
    ├── dashboard_template.html
    ├── download_data.py
    ├── prepare_data.py
    └── visualize_data.py
```

## Getting Started

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/download_data.py
python src/prepare_data.py
python src/analyze_data.py
python src/visualize_data.py
python src/build_dashboard.py
```

Open `dashboard.html` in a browser. It is self-contained and works offline.

## Limitations

- PLACES values are modeled estimates; Kentucky and Pennsylvania have no mental-distress data.
- Data sources cover different years.
- Tract-level results do not describe individuals (ecological fallacy), and residents self-select into neighborhoods.

## License

This project is released under the MIT License. See the [LICENSE](LICENSE) file for details.
