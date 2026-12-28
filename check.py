from tracker import days_done

TODAY = "2027-01-21"
CHECKINS = [
    ("2027-01-01", "read"), ("2027-01-02", "read"), ("2027-01-03", "read"),
    ("2027-01-01", "gym"), ("2027-01-04", "gym"), ("2027-01-06", "gym"),
]

assert days_done(CHECKINS, "read") == 3
assert days_done(CHECKINS, "gym") == 3
assert days_done(CHECKINS, "code") == 0
print("Level 1 OK")
