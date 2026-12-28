from datetime import date, timedelta


def _parse_date(value):
    return date.fromisoformat(value) if isinstance(value, str) else value


def days_done(checkins, resolution):
    """Return how many distinct days have a check-in for resolution."""
    unique_days = {
        _parse_date(checkin_date)
        for checkin_date, res in checkins
        if res == resolution
    }
    return len(unique_days)


def daily_streaks(checkins, resolution, today):
    """Return (longest, current) daily streaks for resolution."""
    days = sorted({
        _parse_date(checkin_date)
        for checkin_date, res in checkins
        if res == resolution
    })
    if not days:
        return (0, 0)

    today_date = _parse_date(today)
    longest = 1
    run = 1
    runs_ending_on = {days[0]: 1}

    for prev, curr in zip(days, days[1:]):
        if curr == prev + timedelta(days=1):
            run += 1
        else:
            run = 1
        if run > longest:
            longest = run
        runs_ending_on[curr] = run

    if today_date in runs_ending_on:
        current = runs_ending_on[today_date]
    elif (today_date - timedelta(days=1)) in runs_ending_on:
        current = runs_ending_on[today_date - timedelta(days=1)]
    else:
        current = 0

    return (longest, current)


def freeze_streaks(checkins, resolution, today):
    """Return (longest, current) daily streaks with 1 freeze per calendar month."""
    day_set = {
        _parse_date(checkin_date)
        for checkin_date, res in checkins
        if res == resolution
    }
    if not day_set:
        return (0, 0)

    today_date = _parse_date(today)
    start_day = min(day_set)
    end_day = today_date - timedelta(days=1)

    used_freeze_months = set()
    streak = 0
    longest = 0
    current_day = start_day

    while current_day <= end_day:
        month_key = (current_day.year, current_day.month)
        if current_day in day_set:
            streak += 1
            if streak > longest:
                longest = streak
        elif month_key not in used_freeze_months:
            used_freeze_months.add(month_key)
        else:
            streak = 0
        current_day += timedelta(days=1)

    if today_date in day_set:
        streak += 1
        if streak > longest:
            longest = streak

    return (longest, streak)


def weekly_streaks(checkins, resolution, per_week, today):
    """Return (longest, current) streaks in Monday-Sunday weeks meeting per_week."""
    day_set = {
        _parse_date(checkin_date)
        for checkin_date, res in checkins
        if res == resolution
    }
    if not day_set:
        return (0, 0)

    today_date = _parse_date(today)
    current_week_monday = today_date - timedelta(days=today_date.weekday())

    days_by_week = {}
    for d in day_set:
        monday = d - timedelta(days=d.weekday())
        days_by_week.setdefault(monday, set()).add(d)

    first_week = min(days_by_week)
    week_monday = first_week
    streak = 0
    longest = 0

    while week_monday < current_week_monday:
        if len(days_by_week.get(week_monday, ())) >= per_week:
            streak += 1
            if streak > longest:
                longest = streak
        else:
            streak = 0
        week_monday += timedelta(days=7)

    if len(days_by_week.get(current_week_monday, ())) >= per_week:
        streak += 1
        if streak > longest:
            longest = streak

    return (longest, streak)
