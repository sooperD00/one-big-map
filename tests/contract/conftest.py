"""Records in their JSON form. Tests load them with model_validate_json, as any
record read back from JSON must be."""

import copy

import pytest

SQUARE = [
    [-112.60, 33.40],
    [-112.59, 33.40],
    [-112.59, 33.41],
    [-112.60, 33.41],
    [-112.60, 33.40],
]


@pytest.fixture
def parcel_json() -> dict:
    return {
        "county_fips": "04013",
        "apn_normalized": "50385011",
        "apn_raw": "503-85-011",
        "geometry": {"type": "Polygon", "coordinates": [copy.deepcopy(SQUARE)]},
        "computed_acres": 640.48,
        "assessor_acres": 640.0,
        "owner_name_raw": "DOUGLAS RANCH LAND COMPANY LLC",
        "owner_name_normalized": "DOUGLAS RANCH LAND CO LLC",
        "owner_norm_version": "owner-norm@1",
        "owner_redacted": False,
        "mail_address": {
            "line1": "100 W EXAMPLE ST",
            "line2": None,
            "city": "PHOENIX",
            "state": "AZ",
            "postal_code": "85001",
            "country": "USA",
            "care_of": None,
        },
        "jurisdiction": "BUCKEYE",
        "zoning": "R-43",
        "plss": "9 4N 5W",
        "last_sale_date": "2022-06-01",
        "last_sale_price": 1500000,
        "last_sale_deed_id": "20220412345",
        "source_name": "maricopa@1",
        "source_fetched_at": "2026-09-30T19:04:11Z",
    }


@pytest.fixture
def answer_json() -> dict:
    """The spec's LayerAnswer example, verbatim."""
    return {
        "layer": "slope",
        "layer_version": "1",
        "parcel_id": ["04013", "50385011"],
        "question": "Is the grade buildable?",
        "value": 2.3,
        "units": "percent",
        "statistic": "mean",
        "verdict": "pass",
        "threshold_set": "solar-utility-scale@0.4.0",
        "rule": "mean_slope_pct 2.3 <= pass_max_pct 5.0",
        "source": "USGS 3D Elevation Program (3DEP) bare-earth DEM",
        "source_date": None,
        "fetched_at": "2026-09-30T19:04:11Z",
        "from_cache": False,
        "stale": False,
        "resolution_m": 10,
        "positional_error_m": None,
        "positional_error_basis": None,
        "method": "Horn slope on a 10 m elevation grid exported in EPSG:26949; mean over cells inside the parcel buffered inward 10 m",
        "caveats": [],
        "detail": {
            "max_slope_pct": 11.4,
            "fraction_over_pass_max": 0.031,
            "fraction_over_flag_max": 0.004,
            "cell_count": 25640,
        },
    }
