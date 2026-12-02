"""Join parcels, hail and permits into a ranked candidate list."""
import datetime as dt
import math
import os
import pandas as pd

from . import config


def _miles(lat1, lon1, lat2, lon2):
    p = math.pi / 180
    a = (math.sin((lat2 - lat1) * p / 2) ** 2
         + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2)
    return 3958.8 * 2 * math.asin(math.sqrt(a))


def _norm_addr(s: pd.Series) -> pd.Series:
    return s.fillna("").str.upper().str.replace(r"[^A-Z0-9 ]", "", regex=True).str.split().str.join(" ")


def build() -> pd.DataFrame:
    parcels = pd.read_csv("data/parcels.csv")
    year = dt.date.today().year
    parcels["roof_age_proxy"] = year - parcels["BUILT_YR"]
    df = parcels[parcels["roof_age_proxy"] >= config.MIN_ROOF_AGE_YEARS].copy()

    # Hail hits near each home.
    df["hail_hits"] = 0
    if os.path.exists("data/hail.csv"):
        hail = pd.read_csv("data/hail.csv").dropna(subset=["Lat", "Lon"])
        pts = list(zip(hail["Lat"], hail["Lon"]))
        df["hail_hits"] = [
            sum(_miles(la, lo, h1, h2) <= config.HAIL_RADIUS_MILES for h1, h2 in pts)
            if pd.notna(la) else 0
            for la, lo in zip(df["lat"], df["lon"])
        ]

    # Exclude recent roofing permits. Expects data/permits.csv with columns address, issued_date.
    df["recent_reroof"] = False
    if os.path.exists("data/permits.csv"):
        permits = pd.read_csv("data/permits.csv", parse_dates=["issued_date"])
        cutoff = pd.Timestamp(year - config.PERMIT_EXCLUDE_YEARS, 1, 1)
        recent = set(_norm_addr(permits.loc[permits["issued_date"] >= cutoff, "address"]))
        df["recent_reroof"] = _norm_addr(df["PARCEL_ADD"]).isin(recent)
        df = df[~df["recent_reroof"]]

    df["score"] = df["roof_age_proxy"].clip(upper=60) + 10 * df["hail_hits"].clip(upper=3)
    return df.sort_values("score", ascending=False)


if __name__ == "__main__":
    out = build()
    out.to_csv("data/candidates.csv", index=False)
    print(f"wrote data/candidates.csv ({len(out)} rows)")
