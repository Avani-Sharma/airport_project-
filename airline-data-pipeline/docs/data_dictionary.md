# Data Dictionary

## Source data
| Source | Location | Format | Notes |
|---|---|---|---|
| Flight on-time data (2023) | `s3://flightdata-2023/year-2023/` | CSV | US BTS On-Time Performance style columns (~110) |
| Airport reference | `s3://flightdata-2023/airport_json/` | JSON (multiline) | Used for latitude / longitude; filtered to `country = 'United States'` |

## Columns added in Bronze (`flight_catalog.bronze.flight_bronze`)
| Column | Meaning |
|---|---|
| `source_file` | File path the row came from (`_metadata.file_path`) |
| `ingestion_timestamp` | Time the row was ingested |
| `flightdate_DQ` | 1 if `FlightDate` is null |
| `reportingairline_DQ` | 1 if `Reporting_Airline` is null |
| `origin_DQ` / `destination_DQ` | 1 if `Origin` / `Dest` is null |
| `arrival_DQ` | 1 if `ArrDelay` is null for a flight that was NOT cancelled and NOT diverted |
| `departuredelay_DQ` | 1 if `DepDelay` is outside -60 to 840 minutes (cancelled flights are ignored) |
| `similarroute_DQ` | 1 if `Origin == Dest` |
| `distance_DQ` | 1 if `Distance` is outside 1 to 16000 |
| `total_flag` | Sum of all DQ flags |
| `dataframe_clean` | 1 if `total_flag = 0`, else 0 |

## Columns added in Silver
| Column | Logic |
|---|---|
| `CRSDepTime_minutes`, `CRSArrTime_minutes` | `hour * 60 + minutes` (2400 treated as 0) |
| `isCancelled`, `isDiverted` | `Cancelled == 1`, `Diverted == 1` |
| `isDepartureDelay`, `isArrivalDelay` | `DepDel15 == 1`, `ArrDel15 == 1` |
| `arrivalcategory` | cancelled / early (<0) / ontime (0-10) / minor delay (10-45) / major delay (46-120) / very severe delay (>120) / other reason |
| `cause_delay_sum` | Carrier + Weather + NAS + Security + LateAircraft delay (nulls = 0) |
| `cause_delay_mismatch_dataquality` | 1 if the delayed, non-cancelled flight has `abs(cause_delay_sum - ArrDelay) > 10` |
| `day_name`, `weekend` | Day name from `FlightDate`; weekday / weekend label |
| `airline_code`, `origin_code`, `dest_code` | Upper-cased and trimmed codes |
| `cancellation_reason` | A = Carrier, B = Weather, C = National Air System, D = Security |
| `start_date`, `end_date` | SCD Type 2 columns (`current_date`, `9999-01-01`) |

## Gold tables (Snowflake `AIRLINE.GOLD`)
| Table | Grain | Used for |
|---|---|---|
| `FLIGHT_ANALYTICS` | 1 row per flight | Base table (silver + airport coordinates, calculated distance) |
| `AIRLINE_MONTHLY_DETAIL` | year, month, airline | Airline KPIs, on-time trend |
| `AIRPORT_MONTHLY_DETAILS` | year, month, origin airport | Airport traffic and delay KPIs |
| `ROUGHT_MONTHLY_DETAIL` | year, month, origin, destination | Route performance (name kept from the SQL; means "route") |
| `DELAY_CAUSE` | year, month, origin airport | Delay minutes by cause |
