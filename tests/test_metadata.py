from app.rag.metadata import extract_policy_metadata


def test_india_leave_policy_metadata():
    metadata = extract_policy_metadata("India_Leave_Policy_2026.md")

    assert metadata["country"] == "INDIA"
    assert metadata["category"] == "LEAVE"
    assert metadata["policy_year"] == 2026
    assert metadata["scope"] == "COUNTRY"


def test_us_leave_policy_metadata():
    metadata = extract_policy_metadata("US_Leave_Policy_2026.md")

    assert metadata["country"] == "USA"
    assert metadata["category"] == "LEAVE"
    assert metadata["policy_year"] == 2026


def test_global_travel_policy_metadata():
    metadata = extract_policy_metadata("Global_Travel_Expense_Policy.md")

    assert metadata["country"] == "GLOBAL"
    assert metadata["category"] == "TRAVEL"
    assert metadata["scope"] == "GLOBAL"


def test_unknown_policy_metadata():
    metadata = extract_policy_metadata("Employee_Handbook.md")

    assert metadata["country"] == "UNKNOWN"
    assert metadata["category"] == "OTHER"
    assert metadata["policy_year"] is None
