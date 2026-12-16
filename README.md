# Disease Spread Lab: Interactive SIR Simulation

CSE 101 Barrett Honors Project. Pranathi Yernena. Professor Sadri.

An interactive website that simulates how a disease spreads through a population, using a Susceptible–Infectious–Recovered (SIR) model. Users move sliders to change six inputs and see the results, the equations, and a comparison with real WHO COVID-19 data.

> Educational model only. Not medical advice and not a prediction of a real outbreak.

## File index

```
disease-spread-lab/
├── README.md                     Project overview (this file)
├── requirements.txt              Package list for the website (streamlit)
├── .gitignore                    Files Git should skip
├── sir_model.py                  The model: equations, simulation, summary, CSV export
├── who_data.py                   Reads the WHO data and builds the COVID-19 presets
├── app.py                        The website: sliders, charts, equation diagram
├── cli.py                        Terminal version (original project plan)
├── tests.py                      Automated tests for the requirements (R1–R7)
└── data/
    └── who_positivity_2025.csv   WHO weekly COVID-19 test positivity by region
```

## The model

| Symbol | Meaning | Slider range |
|---|---|---|
| N | Total population | 1,000 – 1,000,000 |
| I₀ | Initially infectious people | 1 – N − 1 |
| c | Contacts per infectious person per day | 0 – 30 |
| p | Transmission probability per contact | 0 – 1 |
| d | Average infectious period (days) | 1 – 21 |
| R₀ | Initially immune people | 0 – N − I₀ |

Each day:

- New infections: **X = min(S, c · p · S · I / N)**
- New recoveries: **Y = min(I, I / d)**
- Next day: **S′ = S − X, I′ = I + X − Y, R′ = R + Y**

X and Y are both calculated from the start-of-day values, so S + I + R always equals N. The simulation runs Day 0 to Day 119 (120 days).

**Assumptions:** closed population (no births, deaths, or travel), everyone mixes equally, the parameters don't change over time, no exposed stage, and no reinfection.

## COVID-19 presets (WHO data)

`data/who_positivity_2025.csv` holds weekly SARS-CoV-2 test positivity for 7 WHO regions, 6 January – 2 February 2025, from Table 1 of the *WHO COVID-19 Epidemiological Update, Edition 177* (12 March 2025).

Each preset is built so the model's infectious curve changes at the same rate as the WHO positivity:

1. Daily growth factor: g = (week 4 ÷ week 1)^(1/21)
2. In the model, I changes each day by a factor of 1 + c·p·(S/N) − 1/d
3. Solve for c: **c = (g − 1 + 1/d) ÷ (p · S₀/N)**

Values the WHO report does **not** give, chosen by this project (all can be changed with the sliders):

- Population N = 100,000
- p = 0.05 and d = 7 days
- Starting infectious = (week-1 positivity ÷ 10) of N, because positivity only counts people who were tested
- Initially immune = 0

The website plots the WHO trend and the model trend together, with both starting at 100%.

## How to run it

**Website on your computer**

```
pip install -r requirements.txt
streamlit run app.py
```

**Terminal version**

```
python cli.py
```

**Tests**

```
python tests.py
```

## Put the website online (free)

1. Upload this folder to a public GitHub repository.
2. Go to share.streamlit.io and sign in with GitHub.
3. Click **Create app**, pick the repository, and set the main file to `app.py`.
4. Click **Deploy**. You get a link you can share.

## Requirements traceability

| ID | Requirement | Where | Test in tests.py |
|---|---|---|---|
| R1 | Accept six inputs, reject invalid values | `check_parameters()`, sliders in `app.py`, `get_parameters()` in `cli.py` | invalid input checks |
| R2 | S + I + R = N and no negatives every day | `simulate_sir()` | conservation and negatives loop |
| R3 | Store and display daily S, I, R | `simulate_sir()`, chart in `app.py`, table in `cli.py` | 120 rows |
| R4 | Peak, peak day (ties go to the earlier day), final totals | `calculate_summary()` | tie test |
| R5 | CSV with header and 120 data rows | `export_csv()`, download button | CSV read-back |
| R6 | Zero-contact and initial-immunity checks | `simulate_sir()` | zero contacts, immunity |
| R7 | Compare two scenarios changing one parameter | scenario section of `app.py`, `compare_scenarios()` in `cli.py` | more contacts test |

## References

- CDC, "Infectious disease transmission models": https://www.cdc.gov/cfa-modeling-and-forecasting/about/explainer-transmission-models
- CDC, "Rt: Estimating the direction of disease transmission": https://www.cdc.gov/cfa-modeling-and-forecasting/modeling-handbook/mh-rt
- WHO, *COVID-19 Epidemiological Update, Edition 177* (12 March 2025), Table 1.
