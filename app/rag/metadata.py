import re
from pathlib import Path
from typing import TypedDict


class PolicyMetadata(TypedDict):
    country: str
    category: str
    policy_year: int | None
    policy_version: str
    scope: str


def extract_policy_metadata(
    file_name: str,
) -> PolicyMetadata:
    """
    Extract basic policy metadata from filename.
    """

    name = Path(file_name).stem.upper()

    if name.startswith("INDIA_"):
        country = "INDIA"
        scope = "COUNTRY"
    elif name.startswith(("US_", "USA_")):
        country = "USA"
        scope = "COUNTRY"
    elif name.startswith("GLOBAL_"):
        country = "GLOBAL"
        scope = "GLOBAL"
    else:
        country = "UNKNOWN"
        scope = "UNKNOWN"

    if "LEAVE" in name:
        category = "LEAVE"
    elif "TRAVEL" in name:
        category = "TRAVEL"
    elif "EXPENSE" in name:
        category = "EXPENSE"
    else:
        category = "OTHER"

    year_match = re.search(r"(20\d{2})", name)

    policy_year = int(year_match.group(1)) if year_match else None

    return {
        "country": country,
        "category": category,
        "policy_year": policy_year,
        "policy_version": "1.0",
        "scope": scope,
    }
