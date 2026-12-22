# ECO346 – Lab (Fall 2026): Part II

**Registration No.:** FA24-BED-094 (N = 94)  
**Language:** Python (GeoPandas, mapclassify, Matplotlib), run in Google Colab  
**Focus country:** Iceland (k = 94) **Focus district:** Tando Allah Yar (k = 94, `dist_code` 325)  
**My changes:** **W2** (N = 94 is even): Robinson projection. **D1** (94 mod 3 = 1): domestic remittances.

Data are read directly from `https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/` (no local copies).

## Repository structure

```
ECO346-LAB-FA24-BED-094/
├── code/
│   └── lab_part2.py                       # runs in a single Colab / Jupyter cell
├── figures/
│   ├── fig_w2_robinson_vs_equal_earth.svg
│   └── fig_d1_domestic_vs_foreign.svg
└── README.md
```

To reproduce: paste `code/lab_part2.py` into one cell and run it. It prints every number reported below.

---

## Q13 – W2: Robinson projection

I redrew my Assignment 3 map of 2023 remittances (% of GDP) in Robinson (ESRI:54030) beside the Equal Earth version, with the same palette and the same classes. Antarctica is omitted. Sanity check: 144 of 177 map units have a 2023 value (best key `ISO_A3_EH`, Kosovo recoded), as in Assignment 3.

![W2](figures/fig_w2_robinson_vs_equal_earth.svg)

**Continent share of area (%, Antarctica excluded):**

| Continent | Web Mercator | Equal Earth | Robinson |
|---|---|---|---|
| Asia | 14.4 | 23.1 | 21.9 |
| Africa | 10.2 | 22.2 | **19.2** |
| North America | 34.6 | 18.1 | 20.9 |
| Europe | 31.1 | 17.1 | **20.7** |
| South America | 6.4 | 13.2 | 11.5 |
| Oceania | 3.3 | 6.3 | 5.7 |

(The Robinson column sums to 99.9 because of rounding.)

| Result | Value |
|---|---|
| Africa's share in Robinson | **19.2%** |
| Europe's share in Robinson | **20.7%** |
| Iceland's area in Robinson ÷ area in Equal Earth | **1.29** (138,715 km² vs 107,879 km²) |

**Prediction compared with the result (80 words):** I was right on both. Robinson made Iceland larger: its area is 1.29 times its Equal Earth area, because Robinson inflates high latitudes. Africa's share fell from 22.2% to 19.2%, between Mercator's 10.2% and Equal Earth, nearer Equal Earth. I did not predict how mild the change is: Europe rises only to 20.7%, not Mercator's 31.1%. Chapter 7 idea: only an equal-area projection keeps area honest in a choropleth; a compromise projection reduces the distortion but does not remove it.

---

## Q14 – D1: domestic remittances

I mapped the share of households receiving domestic remittances (`hh_inc_remit_dom > 0`, survey-weighted with `hhweight`, missing values left out) with five Fisher–Jenks classes, beside my Assignment 4 map of foreign remittances. Gilgit-Baltistan, Azad Jammu and Kashmir and the five unsurveyed Balochistan districts are gray and labeled "not surveyed"; a black dot marks each of the 7 districts with fewer than 50 households. Projection: Albers Equal-Area Conic.

![D1](figures/fig_d1_domestic_vs_foreign.svg)

| Result | Value |
|---|---|
| Domestic Fisher–Jenks upper break values (%) | **4.273, 12.277, 25.037, 40.445, 65.091** |
| Class intervals | 0.0–4.3, >4.3–12.3, >12.3–25.0, >25.0–40.4, >40.4–65.1 |
| Districts per class | 65 / 31 / 21 / 6 / 3 |
| Districts with a domestic share of exactly zero | **27** (foreign: 43) |
| Tando Allah Yar, domestic share | **1.58%** (foreign share 0.00%; 88 households) |
| Tando Allah Yar, domestic Fisher–Jenks class | **1** (foreign class was also 1) |

Check: the foreign map reproduces Assignment 4 (breaks 2.746, 8.390, 15.844, 25.892, 37.683; 43 zero districts).

**Prediction compared with the result (78 words):** I was right on both. Tando Allah Yar's domestic share is 1.58%, above its zero foreign share, and zero-share districts fell from 43 to 27. I missed that domestic remittances are not evenly spread: Balochistan still has 19 zero districts and the highest district reaches 65.1%. Chapter 7 idea: Fisher-Jenks breaks depend on each variable's distribution, so the new breaks differ and colours cannot be compared across the two maps; the focus district is class 1 in both.

---

*Note: I wrote the code and the text with the help of an AI assistant (Claude) and checked every number against my own run output.*
