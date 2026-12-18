import json
import unicodedata
from functools import lru_cache
from pathlib import Path


COUNTRY_DATA_PATH = Path(__file__).parent / "data" / "onu_members.json"

REGION_NAMES = {
    "Africa": "África",
    "Americas": "América",
    "Asia": "Asia",
    "Europe": "Europa",
    "Oceania": "Oceanía",
}


@lru_cache(maxsize=1)
def get_countries():
    with COUNTRY_DATA_PATH.open(encoding="utf-8-sig") as source:
        dataset = json.load(source)

    countries = dataset["countries"]
    if len(countries) != 193:
        raise ValueError(
            "The UN member dataset must contain exactly 193 states."
        )
    return tuple(
        sorted(
            countries,
            key=lambda country: "".join(
                character
                for character in unicodedata.normalize("NFKD", country["name_es"]).casefold()
                if not unicodedata.combining(character)
            ),
        )
    )


def get_country(code):
    normalized_code = code.upper()
    return next(
        (country for country in get_countries() if country["code"] == normalized_code),
        None,
    )


def get_country_by_alpha3(code):
    normalized_code = code.upper()
    return next(
        (country for country in get_countries() if country["cca3"] == normalized_code),
        None,
    )


def get_regions():
    return tuple(
        (region, REGION_NAMES[region])
        for region in REGION_NAMES
        if any(country["region"] == region for country in get_countries())
    )


def flag_asset_path(code):
    if len(code) != 2 or not code.isalpha():
        return ""
    return f"flags/{code.lower()}.svg"
