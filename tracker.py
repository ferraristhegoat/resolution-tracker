from datetime import date, timedelta


def days_done(checkins, resolution):
    """Return how many distinct days have a check-in for resolution."""
    unique_days = {
        checkin_date
        for checkin_date, res in checkins
        if res == resolution
    }
    return len(unique_days)
