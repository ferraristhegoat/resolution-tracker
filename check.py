from tracker import daily_streaks, days_done

TODAY = "2027-01-21"
CHECKINS = [
    ("2027-01-01", "read"), ("2027-01-02", "read"), ("2027-01-03", "read"),
    ("2027-01-01", "gym"), ("2027-01-04", "gym"), ("2027-01-06", "gym"),
]

assert days_done(CHECKINS, "read") == 3
assert days_done(CHECKINS, "gym") == 3
assert days_done(CHECKINS, "code") == 0

assert daily_streaks(CHECKINS, "read", TODAY) == (3, 0)
assert daily_streaks(CHECKINS, "gym", TODAY) == (1, 0)
assert daily_streaks(CHECKINS, "code", TODAY) == (0, 0)
assert daily_streaks(
    [("2027-01-20", "gym"), ("2027-01-21", "gym"), ("2027-01-19", "gym")],
    "gym",
    TODAY,
) == (3, 3)

print("Level 1 & 2 OK")
