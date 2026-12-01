"""Imports from China and from the world, 21 OECD countries, 1988-2024 (UN Comtrade, HS, total).
Writes coding/china_imports.csv (country, year, imports_china_usd, imports_world_usd)."""
import json
import time
import urllib.request

import pandas as pd

CODES = {"AUS": [36], "AUT": [40], "BEL": [56, 58], "CAN": [124], "DNK": [208], "FIN": [246], "FRA": [251], "DEU": [276],
         "GRC": [300], "IRL": [372], "ITA": [380, 381], "JPN": [392], "NLD": [528], "NZL": [554], "NOR": [579], "PRT": [620],
         "ESP": [724], "SWE": [752], "CHE": [757, 756], "GBR": [826], "USA": [842]}
YEARS = list(range(1988, 2025))


def get(rep, years):
    url = (f"https://comtradeapi.un.org/data/v1/get/C/A/HS?reporterCode={rep}&partnerCode=0,156&period="
           + ",".join(map(str, years)) + "&cmdCode=TOTAL&flowCode=M&customsCode=C00&motCode=0&partner2Code=0")
    for _ in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research script"}), timeout=120) as r:
                return json.load(r).get("data", [])
        except Exception:  # noqa: BLE001
            time.sleep(5)
    return []


def main():
    rows = []
    for iso, reps in CODES.items():
        for rep in reps:
            for i in range(0, len(YEARS), 12):
                for x in get(rep, YEARS[i:i + 12]):
                    if x.get("customsCode") == "C00" and str(x.get("motCode")) == "0" and x.get("partner2Code") == 0:
                        rows.append({"country": iso, "reporter": rep, "year": x["refYear"], "partner": x["partnerCode"], "value": x["primaryValue"]})
                time.sleep(1.2)
    df = pd.DataFrame(rows)
    p = df.pivot_table(index=["country", "year"], columns="partner", values="value", aggfunc="sum").rename(columns={0: "imports_world_usd", 156: "imports_china_usd"}).reset_index()
    p.to_csv("coding/china_imports.csv", index=False)
    print(p.groupby("country").year.agg(["min", "max", "count"]).to_string())


if __name__ == "__main__":
    main()
