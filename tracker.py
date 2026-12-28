from datetime import date, datetime, timedelta


def _parse_date(value):
    return date.fromisoformat(value) if isinstance(value, str) else value


def _parse_log_date(raw_date, today_date):
    text = raw_date.strip()
    parsed = None
    if len(text) == 10 and text[4] == "-" and text[7] == "-":
        try:
            parsed = datetime.strptime(text, "%Y-%m-%d").date()
        except ValueError:
            return None
    elif "/" in text:
        parts = text.split("/")
        if len(parts) != 3 or len(parts[2]) != 4:
            return None
        try:
            parsed = datetime.strptime(text, "%m/%d/%Y").date()
        except ValueError:
            return None
    else:
        return None

    if parsed > today_date:
        return None
    return parsed.isoformat()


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


def clean_log(lines, goals, today):
    """Parse messy log lines into (checkins, bad_lines) with 1-based line numbers."""
    today_date = _parse_date(today)
    valid_goals = {res.strip().lower(): goal for res, goal in goals.items()}
    checkins = []
    bad_lines = []

    for line_no, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        if not line:
            bad_lines.append(line_no)
            continue

        parts = line.split(",")
        if len(parts) != 2:
            bad_lines.append(line_no)
            continue

        left = parts[0].strip().lower()
        right = parts[1].strip().lower()

        if left == "undo":
            if right not in valid_goals:
                bad_lines.append(line_no)
                continue
            match_idx = None
            for idx in range(len(checkins) - 1, -1, -1):
                if checkins[idx][1] == right:
                    match_idx = idx
                    break
            if match_idx is None:
                bad_lines.append(line_no)
                continue
            checkins.pop(match_idx)
            continue

        if right not in valid_goals:
            bad_lines.append(line_no)
            continue

        iso_date = _parse_log_date(parts[0], today_date)
        if iso_date is None:
            bad_lines.append(line_no)
            continue

        checkins.append((iso_date, right))

    return (checkins, bad_lines)


def report(lines, goals, today):
    """Return sorted (resolution, days, longest, current, unit) rows."""
    checkins, _ = clean_log(lines, goals, today)
    rows = []

    for res, goal in goals.items():
        res_key = res.strip().lower()
        days = days_done(checkins, res_key)
        if goal == "daily":
            longest, current = freeze_streaks(checkins, res_key, today)
            unit = "days"
        else:
            longest, current = weekly_streaks(checkins, res_key, int(goal), today)
            unit = "weeks"
        rows.append((res_key, days, longest, current, unit))

    rows.sort(key=lambda row: (-row[1], row[0]))
    return rows
