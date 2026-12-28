from tracker import daily_streaks, days_done, freeze_streaks, weekly_streaks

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

assert freeze_streaks(
    [
        ("2027-01-01", "read"), ("2027-01-02", "read"),
        ("2027-01-04", "read"), ("2027-01-05", "read"),
        ("2027-01-06", "read"), ("2027-01-07", "read"),
        ("2027-01-08", "read"),
    ],
    "read",
    TODAY,
) == (7, 0)
assert freeze_streaks([("2027-01-01", "code")], "code", "2027-01-02") == (1, 1)

gym_weeks = [
    ("2027-01-04", "gym"), ("2027-01-05", "gym"), ("2027-01-06", "gym"),
    ("2027-01-11", "gym"), ("2027-01-12", "gym"), ("2027-01-14", "gym"),
    ("2027-01-18", "gym"), ("2027-01-19", "gym"), ("2027-01-21", "gym"),
]
assert weekly_streaks(gym_weeks, "gym", 3, TODAY) == (3, 3)
assert weekly_streaks(CHECKINS, "read", 5, TODAY) == (1, 0)

print("Levels 1-4 OK")
