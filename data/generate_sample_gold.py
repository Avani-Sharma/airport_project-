"""Generate SYNTHETIC sample gold-layer CSVs (not real BTS data) to test the dashboard."""
import csv, random
random.seed(7)
AIRLINES = ["AA", "DL", "UA", "WN", "B6", "AS"]
AIRPORTS = [("ATL","Atlanta, GA"),("DFW","Dallas/Fort Worth, TX"),("DEN","Denver, CO"),("ORD","Chicago, IL"),
            ("LAX","Los Angeles, CA"),("JFK","New York, NY"),("SFO","San Francisco, CA"),("SEA","Seattle, WA"),
            ("LAS","Las Vegas, NV"),("MCO","Orlando, FL")]
out = "data/sample_gold/"
def w(name, rows):
    with open(out + name, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=rows[0].keys()); wr.writeheader(); wr.writerows(rows)
A, P, D = [], [], []
for m in range(1, 13):
    for a in AIRLINES:
        t = random.randint(9000, 15000); c = int(t * random.uniform(.01, .04)); dv = int(t * .003)
        d = int((t - c) * random.uniform(.15, .30)); ot = t - c - d
        A.append(dict(YEAR=2023, MONTH=m, REPORTING_AIRLINE=a, TOTAL_FLIGHTS=t, TOTAL_CANCELLED=c, TOTAL_DIVERTED=dv,
                      DELAYED_NON_CANCELLED=d, ON_TIME_FLIGHTS=ot, ARRIVAL_DELAY_MEDIAN=round(random.uniform(-6, 4), 1),
                      CANCELLED_PCT=round(c/t*100, 2), DELAYED_NON_CANCELLED_PCT=round(d/(t-c)*100, 2), ON_TIME_PCT=round(ot/(t-c)*100, 2)))
    for o, city in AIRPORTS:
        t = random.randint(3000, 10000); c = int(t * .02)
        P.append(dict(YEAR=2023, MONTH=m, ORIGIN=o, ORIGINCITYNAME=city, TOTAL_FLIGHTS=t, TOTAL_CANCELLED=c))
        D.append(dict(YEAR=2023, MONTH=m, ORIGIN=o, ORIGINCITYNAME=city,
                      CARRIER_DELAY_MINUTES=int(t*random.uniform(3, 5)), WEATHER_DELAY_MINUTES=int(t*random.uniform(.5, 1.5)),
                      NAS_DELAY_MINUTES=int(t*random.uniform(2, 4)), SECURITY_DELAY_MINUTES=int(t*.05),
                      LATE_AIRCRAFT_DELAY_MINUTES=int(t*random.uniform(4, 7))))
w("airline_monthly_detail.csv", A); w("airport_monthly_details.csv", P); w("delay_cause.csv", D)
print("sample CSVs written")
