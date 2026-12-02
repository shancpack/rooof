"""Collect NOAA SPC hail reports in Utah for the last N years."""
import datetime as dt
import io
import sys
import pandas as pd
import requests

from . import config

URL = "https://www.spc.noaa.gov/climo/reports/{d:%y%m%d}_rpts_hail.csv"


def fetch(state: str = "UT") -> pd.DataFrame:
    end = dt.date.today()
    start = end - dt.timedelta(days=365 * config.HAIL_YEARS_BACK)
    frames, d = [], start
    s = requests.Session()
    while d <= end:
        r = s.get(URL.format(d=d), timeout=30)
        if r.ok and r.text.count("\n") > 1:
            df = pd.read_csv(io.StringIO(r.text))
            df = df[df["State"] == state]
            if len(df):
                df["date"] = d.isoformat()
                frames.append(df)
        d += dt.timedelta(days=1)
    if not frames:
        return pd.DataFrame(columns=["date", "Size", "Lat", "Lon"])
    out = pd.concat(frames, ignore_index=True)
    out["size_in"] = out["Size"] / 100.0  # SPC reports size in hundredths of an inch
    print(f"  {len(out)} Utah hail reports", file=sys.stderr)
    return out[out["size_in"] >= config.HAIL_MIN_SIZE_IN]


if __name__ == "__main__":
    df = fetch()
    df.to_csv("data/hail.csv", index=False)
    print(f"wrote data/hail.csv ({len(df)} rows)")
