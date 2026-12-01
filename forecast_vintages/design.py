from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "cdcepi/FluSight-forecast-hub"
REV = "0d6fb61fb85ab367882cc6cb37f43c01a93294a3"
TRUTH_BLOB = "089be2e647e3a28ca8e52363813824fb0709637c"
MODELS = ("FluSight-baseline", "FluSight-ensemble", "UMass-AR2")
LEVELS = (0.01, 0.025, *[i / 100 for i in range(5, 100, 5)], 0.975, 0.99)
STATES = [
    "01",
    "02",
    "04",
    "05",
    "06",
    "08",
    "09",
    "10",
    "11",
    "12",
    "13",
    "15",
    "16",
    "17",
    "18",
    "19",
    "20",
    "21",
    "22",
    "23",
    "24",
    "25",
    "26",
    "27",
    "28",
    "29",
    "30",
    "31",
    "32",
    "33",
    "34",
    "35",
    "36",
    "37",
    "38",
    "39",
    "40",
    "41",
    "42",
    "44",
    "45",
    "46",
    "47",
    "48",
    "49",
    "50",
    "51",
    "53",
    "54",
    "55",
    "56",
]
DATES = [date(2025, 11, 1) + timedelta(weeks=i) for i in range(24)]
LAST_TARGET = DATES[-1] + timedelta(weeks=3)
TARGET = "wk inc flu hosp"
