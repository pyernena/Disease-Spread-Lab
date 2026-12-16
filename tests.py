# tests.py
# Checks the requirements from the project plan.
# Run it with:   python tests.py

import csv
from sir_model import DAYS, TOLERANCE, check_parameters, new_infections, new_recoveries
from sir_model import simulate_sir, calculate_summary, export_csv
from who_data import DATA_FILE, load_who_data, make_preset, model_vs_who


def check(name, result):
    # Prints PASS or FAIL. Returns 1 if passed, 0 if failed.
    if result:
        print("PASS:", name)
        return 1
    print("FAIL:", name)
    return 0


passed = 0
total = 0
base = [1000, 10, 5, 0.05, 7, 0]

# R1: input checks
passed += check("valid inputs", check_parameters(base) == "")
passed += check("negative contacts", check_parameters([1000, 10, -1, 0.05, 7, 0]) != "")
passed += check("probability over 1", check_parameters([1000, 10, 5, 1.5, 7, 0]) != "")
passed += check("population of 0", check_parameters([0, 10, 5, 0.05, 7, 0]) != "")
passed += check("infectious period of 0", check_parameters([1000, 10, 5, 0.05, 0, 0]) != "")
passed += check("too many people", check_parameters([1000, 600, 5, 0.05, 7, 500]) != "")
total += 6

# Equations: hand calculated
# X = 5 * 0.05 * 990 * 10 / 1000 = 2.475
passed += check("X hand case", abs(new_infections(990, 10, 1000, 5, 0.05) - 2.475) < TOLERANCE)
# Y = 10 / 7 = 1.428571
passed += check("Y hand case", abs(new_recoveries(10, 7) - 10 / 7) < TOLERANCE)
passed += check("X can't be more than S", new_infections(5, 1000, 1000, 100, 1) == 5)
passed += check("Y can't be more than I", new_recoveries(4, 0.5) == 4)
total += 4

# R2: S + I + R = N and no negatives, every day
series = simulate_sir(base, DAYS)
conserved = True
no_negatives = True
for row in series:
    if abs(row[1] + row[2] + row[3] - 1000) > TOLERANCE:
        conserved = False
    if row[1] < 0 or row[2] < 0 or row[3] < 0:
        no_negatives = False
passed += check("S + I + R = N every day", conserved)
passed += check("no negative values", no_negatives)
passed += check("120 rows (day 0 to 119)", len(series) == 120)
total += 3

# R6: zero contacts means no new infections
zero = simulate_sir([1000, 10, 0, 0.05, 7, 0], DAYS)
passed += check("zero contacts: S stays 990", zero[len(zero) - 1][1] == 990)
total += 1

# R6: initial immunity
immune = simulate_sir([1000, 10, 5, 0.05, 7, 200], DAYS)
passed += check("immunity: S starts at 790", immune[0][1] == 790)
total += 1

# R4: peak with a tie (days 1 and 2 both have I = 3)
small = [[0, 8, 1, 1], [1, 6, 3, 1], [2, 5, 3, 2], [3, 5, 2, 3]]
summary = calculate_summary(small)
passed += check("peak is 3", summary[0] == 3)
passed += check("tie goes to earlier day", summary[1] == 1)
total += 2

# R5: write the CSV, then read it back
export_csv(series, "test.csv")
file = open("test.csv", "r")
rows = list(csv.reader(file))
file.close()
passed += check("CSV header", rows[0] == ["day", "susceptible", "infectious", "recovered"])
passed += check("CSV has 120 data rows", len(rows) - 1 == 120)
total += 2

# R7: more contacts should make a bigger, earlier peak
a = calculate_summary(simulate_sir(base, DAYS))
b = calculate_summary(simulate_sir([1000, 10, 8, 0.05, 7, 0], DAYS))
passed += check("more contacts, bigger peak", b[0] > a[0])
passed += check("more contacts, earlier peak", b[1] < a[1])
total += 2

# WHO presets: data loads and each preset follows the WHO trend
who = load_who_data(DATA_FILE)
passed += check("WHO data has 7 regions", len(who) == 7)
passed += check("each region has 4 weeks", len(who["Global"]) == 4)
close = True
for region in who:
    preset = make_preset(who[region])
    if check_parameters(preset) != "":
        close = False
    result = model_vs_who(simulate_sir(preset, DAYS), who[region])
    # week 4 of model should be within 3 percentage points of WHO
    if abs(result[2][3] - result[1][3]) > 3:
        close = False
passed += check("presets are valid and match WHO week 4", close)
total += 3

print()
print(passed, "out of", total, "tests passed")
