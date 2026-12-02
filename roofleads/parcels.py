"""Download residential parcels for Salt Lake County from UGRC's LIR layer."""
import sys
import pandas as pd
import requests

from . import config

FIELDS = [
    "PARCEL_ID", "PARCEL_ADD", "PARCEL_CITY", "PARCEL_ZIP", "PROP_CLASS",
    "PRIMARY_RES", "HOUSE_CNT", "BUILT_YR", "BLDG_SQFT", "TOTAL_MKT_VALUE",
]
PAGE = 2000


def _where() -> str:
    parts = ["PROP_CLASS IN (%s)" % ",".join(f"'{c}'" for c in config.RESIDENTIAL_CLASSES)]
    if config.CITIES:
        parts.append("PARCEL_CITY IN (%s)" % ",".join(f"'{c}'" for c in config.CITIES))
    return " AND ".join(parts)


def fetch() -> pd.DataFrame:
    rows, offset = [], 0
    while True:
        r = requests.get(config.PARCELS_URL, params={
            "where": _where(), "outFields": ",".join(FIELDS),
            "returnGeometry": "true", "returnCentroid": "true", "outSR": 4326,
            "resultOffset": offset, "resultRecordCount": PAGE, "f": "json",
        }, timeout=120)
        r.raise_for_status()
        data = r.json()
        if "error" in data:
            raise RuntimeError(data["error"])
        feats = data.get("features", [])
        for f in feats:
            a = dict(f["attributes"])
            c = f.get("centroid") or {}
            a["lon"], a["lat"] = c.get("x"), c.get("y")
            rows.append(a)
        print(f"  {len(rows)} parcels", file=sys.stderr)
        if not data.get("exceededTransferLimit") and len(feats) < PAGE:
            break
        offset += len(feats)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = fetch()
    df.to_csv("data/parcels.csv", index=False)
    print(f"wrote data/parcels.csv ({len(df)} rows)")
