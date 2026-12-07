# Airline Data Pipeline (Bronze - Silver - Gold + Dashboard)

An end-to-end data engineering project on US flight on-time data (2023). Raw CSV/JSON files from AWS S3 are cleaned in Databricks using the **medallion architecture**, aggregated into KPI tables in Snowflake, and visualised in an interactive dashboard.

![Architecture](images/architecture.png)

## Dashboard

![Dashboard preview](images/dashboard_preview.png)

> The preview image uses **synthetic demo data**. Plug in your own gold-table exports to see real numbers (see "Run the dashboard").

## Tech stack
- **Storage:** AWS S3
- **Processing:** Databricks, PySpark, Delta Lake (Unity Catalog: `flight_catalog`)
- **Warehouse:** Snowflake (`AIRLINE.GOLD`)
- **Dashboard:** HTML, Chart.js, PapaParse (single file, no server needed)

## Project structure
```
airline-data-pipeline/
├── README.md
├── requirements.txt
├── LICENSE
├── .gitignore
├── notebooks/
│   ├── 01_bronze_layer_airline_project.ipynb
│   └── 02_silver_layer_airline_project.ipynb
├── sql/
│   └── gold_layer.sql
├── dashboard/
│   └── airline_dashboard.html
├── data/
│   ├── generate_sample_gold.py
│   └── sample_gold/            (synthetic CSVs to test the dashboard)
├── docs/
│   ├── data_dictionary.md
│   ├── kpi_definitions.md
│   └── data_quality_rules.md
└── images/
    ├── architecture.png
    └── dashboard_preview.png
```

## Pipeline steps

### 1. Bronze (`notebooks/01_bronze_layer_airline_project.ipynb`)
- Creates catalog `flight_catalog` with `bronze`, `silver`, `gold` schemas.
- Reads flight CSVs and airport JSON from S3, adds `source_file` and `ingestion_timestamp`.
- Profiling: null counts and null %, cancelled / on-time / diverted counts, date range.
- 8 data-quality flags per row, `total_flag` and `dataframe_clean`.
- Writes Delta tables `flight_bronze` and `airport_bronze`.

### 2. Silver (`notebooks/02_silver_layer_airline_project.ipynb`)
- Keeps only clean rows, drops DQ helper columns, removes duplicates.
- Converts scheduled times to minutes, adds boolean flags (cancelled, diverted, delayed).
- Adds arrival category, delay-cause sum and mismatch check, day name, weekend label.
- Standardises airline / origin / destination codes, decodes cancellation reason.
- Adds SCD Type 2 columns (`start_date`, `end_date`).

### 3. Gold (`sql/gold_layer.sql`, Snowflake)
`FLIGHT_ANALYTICS` is the base table; four KPI tables are built from it:
`AIRLINE_MONTHLY_DETAIL`, `AIRPORT_MONTHLY_DETAILS`, `ROUGHT_MONTHLY_DETAIL`, `DELAY_CAUSE`.
KPI formulas are in [docs/kpi_definitions.md](docs/kpi_definitions.md).

### 4. Dashboard (`dashboard/airline_dashboard.html`)
KPI cards (total flights, on-time %, cancelled %, diverted, delayed) plus charts for monthly trend, airline on-time %, top airports and delay causes.

## Run the dashboard
1. Open `dashboard/airline_dashboard.html` in any browser (it shows demo data first).
2. Export your gold tables from Snowflake as CSV, e.g. `SELECT * FROM AIRLINE.GOLD.AIRLINE_MONTHLY_DETAIL;`
3. Click the three upload buttons and pick `airline_monthly_detail.csv`, `airport_monthly_details.csv`, `delay_cause.csv`.
4. To try it without real data, use the files in `data/sample_gold/`.

The page loads Chart.js and PapaParse from cdnjs, so it needs internet access.

## How to run the pipeline
1. In Databricks, run `01_bronze...` then `02_silver...` (update the S3 paths to your bucket).
2. Load the silver output into Snowflake as `AIRLINE.GOLD.FLIGHT_ANALYTICS`.
3. Run `sql/gold_layer.sql` in Snowflake.

Never commit AWS keys, Snowflake passwords or tokens.

## Known issues / improvements
- The uploaded silver notebook ends after reading the bronze tables. The airport join (latitude/longitude, calculated distance) and the silver table write are not in it, although the gold table expects those columns (`origin_iata`, `origin_latitude`, `calculeted_distance`, ...). Add that step to the notebook before publishing.
- Column names differ between silver (`isCancelled`, `arrivalcategory`) and gold (`is_cancelled`, `arrival_catagory`). Align them.
- `weekend` uses `DayOfWeek in (1, 7)`. In the BTS data 1 = Monday and 7 = Sunday, so weekend should likely be `(6, 7)`.
- Deduplication orders by `FlightDate`, which is also a partition key, so which duplicate survives is arbitrary. Order by a real tiebreaker (e.g. `DepTime`).
- `arrivalcategory` uses `between(0, 10)` and `between(10, 45)`, which overlap at 10 (first match wins).
- In `DELAY_CAUSE`, the `*_DELAY_PCT` columns divide delay minutes by flight count, so they are not true percentages. Divide by total delay minutes instead.
- Typos kept for compatibility: `ROUGHT` (route), `calculeted`, `catagory`, `minuts`.

## Data source
US Bureau of Transportation Statistics, On-Time Performance data (2023), plus a US airports dataset with coordinates.
