# Data Quality Rules (Bronze -> Silver)

Every row gets 8 DQ flags in Bronze. Only rows with `total_flag = 0` (`dataframe_clean = 1`) move to Silver.

1. FlightDate must not be null
2. Reporting airline must not be null
3. Origin must not be null
4. Destination must not be null
5. Arrival delay must not be null (unless cancelled or diverted)
6. Departure delay must be between -60 and 840 minutes (unless cancelled)
7. Origin and destination must be different
8. Distance must be between 1 and 16000

Extra checks:
- Airport data keeps only US airports with valid latitude (-90..90) and longitude (-180..180).
- Silver adds `cause_delay_mismatch_dataquality` to flag rows where the sum of delay causes differs from `ArrDelay` by more than 10 minutes.
- Duplicates are removed on `FlightDate + Reporting_Airline + Origin + Dest` (`row_number() = 1`).
