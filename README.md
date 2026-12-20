# SDG 16: Where is homicide rising, and where do we not know?

An interactive dashboard on homicide rates, how they have changed, and where the data run out. Part of a series with one project for each Sustainable Development Goal.

**Finding.** Sub-Saharan Africa has the second highest homicide rate of any region, yet 31 of its 48 countries have no figure for 2020 or later.

![Two charts. Left: the share of countries in each region with a homicide figure for 2020 or later, lowest in Sub-Saharan Africa. Right: homicide rates in Kenya, South Africa and the world, with dots for the years that have figures.](results/gaps_and_trends.png)

## Open the dashboard

Download the project and open `dashboard/index.html` in a browser. It needs no server and no internet connection. You can:

- guess how many African countries have recent figures, then colour the map
- compare any two countries since 1990
- see the biggest rises and falls in ten years
- compare the rates for men and women by region

## Problem

SDG 16 aims to reduce all forms of violence and related deaths. Progress can only be judged where deaths are counted. This project shows both the rates and the gaps.

## Key findings

- The rate in Sub-Saharan Africa was 12.2 per 100,000 people in 2023, behind Latin America and the Caribbean (19.7) and well above the world (5.2). Regional rates include estimates for countries without figures.
- 13 countries in Sub-Saharan Africa have had no figure at all since 1990.
- Of 103 countries that can be compared, the rate fell in 68 and rose in 27. In the other 8 it did not change at one decimal place.
- Worldwide in 2023, 8.3 of every 100,000 men were killed and 2.1 of every 100,000 women.
- Kenya's latest figure is 4.9 per 100,000 people, for 2022.

## Data and ethics

| Series | World Bank code | Original source |
|---|---|---|
| Intentional homicides per 100,000 people | `VC.IHR.PSRC.P5` | UNODC public data portal |
| The same, women | `VC.IHR.PSRC.FE.P5` | UNODC public data portal |
| The same, men | `VC.IHR.PSRC.MA.P5` | UNODC public data portal |
| Population | `SP.POP.TOTL` | United Nations and national statistical offices |

Licence: CC BY 4.0, as stated in the World Bank's record for each series. Download date, web address and checksum for each file are in [`data/sources.json`](data/sources.json).

This is an independent project using public data only. It does not represent the views of any organisation. The data are national and regional rates, with no personal information. Limits to keep in mind:

- A missing figure means none is in this public dataset. It does not mean a country keeps no records.
- Countries define and record homicide differently, so small differences between countries mean little.
- Deaths that were never recorded are missing.
- A change in the rate does not show why it changed.

## Methods

1. **Data gaps.** For each country, the latest year with a figure. A figure for 2020 or later counts as recent.
2. **Ten-year change.** A country's latest figure (2020 or later) minus its figure exactly ten years earlier. Countries with fewer than one million people are left out, because a few deaths move their rate a lot.
3. **No forecast.** Too many countries have gaps, and homicide can change quickly. In Ecuador the rate went from 10.9 in 2013 to 45.7 in 2023.

## Reproduce it

Python 3.13.

```
pip install -r requirements.txt
python src/build.py
python src/check.py
```

`build.py` rebuilds every table and the dashboard data from the files in `data/raw`. `check.py` recalculates the published figures with separate code and confirms they match. To refresh the data, run `python src/download_data.py` first; newer files will change the results. [`notebooks/main.ipynb`](notebooks/main.ipynb) walks through the analysis.

## Future improvements

- Add figures from national statistics offices where the international dataset has none.
- Add other SDG 16 measures, such as trust in the police or birth registration.

Author: Clarence Karanja
