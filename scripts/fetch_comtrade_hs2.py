"""Trade with China by HS 2-digit chapter, 21 OECD countries, 1988-2024 (UN Comtrade), plus GDP and labour force
(World Bank WDI). For the net-exposure measure and the shift-share instrument (scripts/trade_iv.py).
Writes coding/china_trade_hs2.csv (country, year, flow, partner, chapter, value_usd) and coding/wdi_gdp_lf.csv."""
import json
import subprocess
import time

import pandas as pd

from fetch_comtrade import CODES  # noqa: E402  (same reporter codes)

YEARS = list(range(1988, 2025))


def load(url):
    for _ in range(5):
        try:
            out = subprocess.run(["curl", "-s", "--max-time", "180", url], capture_output=True, text=True, check=True).stdout
            return json.loads(out)
        except Exception:  # noqa: BLE001
            time.sleep(8)
    return {}


def fetch(isos):
    """Fetch the listed countries and write one temporary file per country (allows parallel runs)."""
    import os
    os.makedirs("data/raw/comtrade_hs2", exist_ok=True)
    for iso in isos:
        rows = []
        for rep in CODES[iso]:
            for i in range(0, len(YEARS), 6):
                ys = ",".join(map(str, YEARS[i:i + 6]))
                url = (f"https://comtradeapi.un.org/data/v1/get/C/A/HS?reporterCode={rep}&partnerCode=0,156&period={ys}"
                       "&cmdCode=AG2&flowCode=M,X&customsCode=C00&motCode=0&partner2Code=0")
                for x in load(url).get("data", []):
                    if x.get("customsCode") == "C00" and str(x.get("motCode")) == "0" and x.get("partner2Code") == 0:
                        rows.append({"country": iso, "year": x["refYear"], "flow": x["flowCode"], "partner": x["partnerCode"],
                                     "chapter": x["cmdCode"], "value_usd": x["primaryValue"]})
                time.sleep(0.5)
        pd.DataFrame(rows).to_csv(f"data/raw/comtrade_hs2/{iso}.csv", index=False)
        print(iso, len(rows), flush=True)


def main():
    import glob
    df = pd.concat(pd.read_csv(p) for p in sorted(glob.glob("data/raw/comtrade_hs2/*.csv")))
    df = df.groupby(["country", "year", "flow", "partner", "chapter"], as_index=False).value_usd.sum()
    df.to_csv("coding/china_trade_hs2.csv", index=False)
    w = []
    for ind, lab in (("NY.GDP.MKTP.CD", "gdp_usd"), ("SL.TLF.TOTL.IN", "labour_force")):
        url = f"https://api.worldbank.org/v2/country/{';'.join(CODES)}/indicator/{ind}?format=json&date=1985:2024&per_page=2000"
        for x in load(url)[1]:
            w.append({"country": x["countryiso3code"], "year": int(x["date"]), "var": lab, "value": x["value"]})
    pd.DataFrame(w).pivot_table(index=["country", "year"], columns="var", values="value").reset_index().to_csv("coding/wdi_gdp_lf.csv", index=False)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "fetch":
        fetch(sys.argv[2:] or list(CODES))
    else:
        main()
