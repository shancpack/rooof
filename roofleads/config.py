"""Tunable settings for the target list."""

PARCELS_URL = (
    "https://services1.arcgis.com/99lidPhWCzftIe9K/ArcGIS/rest/services/"
    "Parcels_SaltLake_LIR/FeatureServer/0/query"
)

# Cities to include (LIR PARCEL_CITY values). Empty list = whole county.
CITIES = ["SALT LAKE CITY"]

# Residential property classes in the LIR schema.
RESIDENTIAL_CLASSES = ["Residential"]

# Asphalt shingles typically last ~20-25 years in Utah's climate.
MIN_ROOF_AGE_YEARS = 18

# Hail settings.
HAIL_YEARS_BACK = 3
HAIL_MIN_SIZE_IN = 1.0
HAIL_RADIUS_MILES = 3.0

# Homes with a roofing permit in this many years are excluded.
PERMIT_EXCLUDE_YEARS = 15
