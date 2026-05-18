# Event-Driven NYC Mobility Demand Forecasting

### A DS + DE portfolio project, built around the 2026 World Cup

## The project in one line

A pipeline that ingests years of NYC subway ridership, learns how large public events shift station-level demand, forecasts the demand spikes around World Cup fan zones and transit hubs in June and July 2026, and then validates those forecasts against reality as the tournament actually happens.

## Why this framing

The eight NY/NJ matches are at MetLife Stadium in East Rutherford, NJ, but NYC itself runs fan zones across all five boroughs plus a Rockefeller Center fan village, and Penn Station funnels crowds toward the NJ Transit service to the stadium. That makes NYC subway ridership the cleanest place to observe the World Cup demand signal.

The hard part, and the actual intellectual content of the project, is that you have no historical World-Cup-in-NYC data to train on. The fix is the whole idea: you train on the general class of "large event near a station" using NYC's deep event history, and the World Cup becomes your test case, not your training data.

## Data sources (verified)

**MTA Subway Hourly Ridership** is the primary substrate. It lives on data.ny.gov, gives ridership by station complex and fare class at hourly granularity, and has history from February 2022. It is split into two datasets: 2020-2024 (dataset id `wujg-7c2s`) and Beginning 2025 (dataset id `5wq4-mkjj`). Pull it through the Socrata API. No key is required for moderate use; a free Socrata app token raises rate limits.

**NYC Permitted Event Information - Historical** supplies the event features. It is on NYC Open Data (dataset id `bkfu-528j`) and lists approved event applications from 2008: parades, festivals, street fairs, and public gatherings. It leans toward street-level events, which is the correct analog for World Cup fan zones and villages. If you want stadium games and large concerts as well, supplement with a small hand-built list of dates; that is optional, not required.

**Open-Meteo** supplies weather. It is free, needs no API key, and offers both a historical archive and a forecast, by latitude and longitude.

**Citi Bike GBFS feed** (`gbfs.citibikenyc.com/gbfs/en/station_status.json`, no auth) is an OPTIONAL stretch component only. Use it solely if you finish early and want a "real-time streaming ingestion" bullet. It is not part of core scope.

## Stack (chosen for a solo build under time pressure)

- **Ingestion:** Python, `requests` or `sodapy` for Socrata, an Open-Meteo client. Loaders must be idempotent, meaning re-running them does not create duplicate rows.
- **Storage:** DuckDB. A single file, zero operational overhead, and it handles this data volume easily. Postgres is the alternative if you specifically want that word on a resume, but it costs setup and maintenance time you do not have this summer. DuckDB is the right call.
- **Transformations:** dbt with the dbt-duckdb adapter, structured as raw, then staging, then marts. dbt is a strong and recognizable data engineering signal.
- **Orchestration:** a GitHub Actions cron job for the scheduled data pulls. Zero infrastructure, free, and visibly scheduled. Dagster or Prefect can be layered on later if you want the orchestrator bullet specifically.
- **Modeling:** LightGBM plus scikit-learn, with proper time-series cross-validation.
- **Showcase:** a Streamlit dashboard showing forecast versus actual per station complex, updating through the tournament. Optionally a small FastAPI scoring endpoint, which is a fast add since you have built FastAPI before.

## Modeling approach

**Target:** ridership per station complex per hour, for roughly 20 to 30 target stations (fan-zone-adjacent stations plus Penn Station plus major hubs). Pick the target stations in Week 0. Do not model the whole system; that is scope creep and it dilutes the event signal.

**Baseline (must beat):** seasonal-naive, meaning the same hour on the same weekday averaged over recent weeks. Every improvement you claim is measured against this number.

**Model:** gradient-boosted trees on a tabular feature set:

- Calendar: hour, day-of-week, month, holiday flags.
- Lags and rolling means of ridership at the station complex.
- Weather: temperature and precipitation.
- Event features: count and proximity of permitted events near the station that day, event type, and expected size.

**Evaluation:** rolling-origin cross-validation. Critically, hold out past event windows the model never saw, predict ridership around historical parades and festivals, and report error separately for event-window hours versus normal hours. The honest question is whether the model adds value when events happen, not just whether it lowers overall error.

**World Cup application:** inject the fan zones and match windows as known future events, forecast demand at the target stations for each match day, and then as actuals post, compute forecast-versus-actual error.

## Timeline

Anchors: today is May 18, the first NY/NJ match is June 13, the final is July 19, and CSCI 102 runs through August 12.

- **Week 0 (May 18 to 24):** Lock scope. Set up the repo and environment. Pull samples of all three datasets and confirm you can join them on station and time. Define the prediction target precisely. Pick the 20 to 30 target station complexes.
- **Week 1 (May 25 to 31):** Build idempotent ingestion for MTA ridership, permitted events, and Open-Meteo weather into DuckDB. Stand up the dbt project with raw and staging models.
- **Week 2 (June 1 to 7):** Build the feature marts in dbt. Build and score the seasonal-naive baseline. Lock the baseline numbers.
- **Week 3 (June 8 to 12):** Train the gradient-boosted model, run time-series cross-validation, and beat the baseline on held-out historical event windows. Freeze model v1. HARD DEADLINE: June 12, the day before the opener.
- **Weeks 4 to 8 (June 13 to July 19, tournament):** Generate match-window forecasts. The GitHub Actions cron pulls fresh ridership as it posts. Build the Streamlit dashboard. Each match weekend, log forecast versus actual and fix only obvious feature misses.
- **Weeks 9 to 10 (July 20 to August 1):** Write up results: a backtest report, the tournament forecast-versus-actual analysis, and an error breakdown. Polish the README with the headline result at the top, the dashboard, and the repo.
- **August 2 to 12:** CSCI 102 finals. The project is done; light polish only.

Time budget: roughly 8 to 12 hours per week, less during CSCI 102 exam weeks.

## Honest risks and the cut line

The event effect may turn out modest or noisy, and the model may only narrowly beat the baseline on event windows. That is still a good outcome if you report it honestly. "I rigorously quantified how much predictable signal events add to station demand" is a legitimate finding. The failure mode to avoid is tuning the model until you get a flattering number; do not do that.

The cut line: if the summer compresses, everything through Week 3 (ingestion, a baseline, a model that beats it, and a backtest report) is already a complete and defensible project. The tournament live-validation is upside, not a requirement. Protect your CSCI 102 grade first.

## Why this serves your goal

This is one artifact that demonstrates the data engineering horizontal (idempotent ingestion, a warehouse, dbt transformations, scheduled orchestration) and the data science vertical (forecasting, time-series cross-validation, baseline-anchored evaluation), plus a live forecast-versus-actual story that almost no student portfolio can show. That is the T-shape demonstrated rather than claimed.

```
Language and core libraries: Python, with pandas and numpy for data wrangling.
Ingestion: requests or sodapy to pull from the Socrata API (MTA ridership and NYC events), plus an Open-Meteo call for weather.
Storage: DuckDB, a single-file analytical database.
Transformations: dbt with the dbt-duckdb adapter, structured as raw, staging, then marts.
Orchestration: GitHub Actions on a cron schedule for the recurring data pulls.
Modeling: LightGBM plus scikit-learn, with time-series cross-validation.
Showcase and serving: Streamlit for the forecast-versus-actual dashboard, optionally a small FastAPI endpoint.
```
