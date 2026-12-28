from tracker import report


def format_report(lines, goals, today):
    rows = report(lines, goals, today)
    return [
        f"{res}: {days} days done, longest streak {longest} {unit}, current {current} {unit}"
        for res, days, longest, current, unit in rows
    ]
