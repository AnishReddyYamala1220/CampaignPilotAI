
from reporting_rules import get_report_status

as_of = "2026-06-05"

tests = [
    {
        "name": "Boston video uninstall",
        "report": {
            "reported_on": "2026-06-03",
            "settles_on": None,
            "numerator": 3
        },
        "expected": "confirmed"
    },
    {
        "name": "Seattle text uninstall",
        "report": {
            "reported_on": "2026-06-05",
            "settles_on": "2026-06-08",
            "numerator": None
        },
        "expected": "pending"
    },
    {
        "name": "Future report",
        "report": {
            "reported_on": "2026-06-08",
            "settles_on": None,
            "numerator": 0
        },
        "expected": "unavailable"
    },
    {
        "name": "Missing measurement",
        "report": {
            "reported_on": "2026-06-03",
            "settles_on": None,
            "numerator": None
        },
        "expected": "unavailable"
    }
]

for test in tests:
    actual = get_report_status(
        test["report"], as_of, "numerator"
    )

    result = "PASS" if actual == test["expected"] else "FAIL"

    print(
        f"{result}: {test['name']} | "
        f"Expected={test['expected']} | Actual={actual}"
    )
