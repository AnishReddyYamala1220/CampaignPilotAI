from datetime import date


def get_report_status(report, as_of, value_field):
    cutoff = date.fromisoformat(str(as_of)[:10])
    reported_on = report.get("reported_on")
    if not reported_on or date.fromisoformat(str(reported_on)[:10]) > cutoff:
        return "unavailable"
    settles_on = report.get("settles_on")
    value = report.get(value_field)
    if settles_on and date.fromisoformat(str(settles_on)[:10]) > cutoff:
        return "pending"
    if value is None:
        return "unavailable"
    return "confirmed"
