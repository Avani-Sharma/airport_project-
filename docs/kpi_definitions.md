# KPI Definitions

| KPI | Formula |
|---|---|
| Total flights | count of flights |
| Cancelled % | `total_cancelled / total_flights * 100` |
| Delayed (non-cancelled) % | `delayed_non_cancelled / (total_flights - total_cancelled) * 100` |
| On-time % | `on_time_flights / (total_flights - total_cancelled) * 100` |
| Diverted % | `total_diverted / total_flights * 100` |
| Departure delayed % | `total_departure_delayed / total_flights * 100` |
| Arrival delayed % | `total_arrival_delayed / total_flights * 100` |
| Arrival delay median | `APPROX_PERCENTILE(ArrDelay, 0.5)` over non-cancelled flights |
| Delay minutes by cause | `SUM` of Carrier, Weather, NAS, Security, LateAircraft delay |

A flight is **arrival delayed** when `ArrDel15 = 1` (15+ minutes late) and **on-time** when it is not cancelled and not arrival delayed.
