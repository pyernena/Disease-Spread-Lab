# sir_model.py
# The SIR model itself. Uses only basic Python (no packages).
# Both the website (app.py) and the terminal version (cli.py) use this file.
#
# S = susceptible, I = infectious, R = recovered, N = total population
# c = contacts per day, p = transmission probability, d = infectious days
#
# New infections:  X = min(S, c * p * S * I / N)
# New recoveries:  Y = min(I, I / d)
# Next day:        S = S - X,  I = I + X - Y,  R = R + Y

import csv

DAYS = 119
TOLERANCE = 0.000001


def check_parameters(params):
    # Input: list [N, I0, c, p, d, R0]
    # Output: an error message (string), or "" if everything is valid
    N = params[0]
    I0 = params[1]
    c = params[2]
    p = params[3]
    d = params[4]
    R0 = params[5]

    if N <= 0:
        return "Population must be more than 0."
    if I0 < 0 or R0 < 0:
        return "Starting infectious and immune can't be negative."
    if c < 0:
        return "Contacts can't be negative."
    if p < 0 or p > 1:
        return "Probability must be between 0 and 1."
    if d <= 0:
        return "Infectious period must be more than 0."
    if I0 + R0 > N:
        return "Infectious + immune can't be more than the population."
    return ""


def new_infections(S, I, N, c, p):
    # Inputs: S, I, N, c, p
    # Output: X (new infections today)
    X = c * p * S * I / N
    if X > S:
        X = S
    return X


def new_recoveries(I, d):
    # Inputs: I, d
    # Output: Y (new recoveries today)
    Y = I / d
    if Y > I:
        Y = I
    return Y


def simulate_sir(params, days):
    # Inputs: list [N, I0, c, p, d, R0] and number of days
    # Output: list of rows, each row is [day, S, I, R, X, Y]
    #   X and Y are the new infections/recoveries that happened
    #   going INTO that day (0 on day 0).
    N = params[0]
    c = params[2]
    p = params[3]
    d = params[4]

    I = params[1]
    R = params[5]
    S = N - I - R

    series = []
    series.append([0, S, I, R, 0, 0])

    for day in range(1, days + 1):
        # find X and Y from today's values first
        X = new_infections(S, I, N, c, p)
        Y = new_recoveries(I, d)

        # then update all three
        S = S - X
        I = I + X - Y
        R = R + Y

        series.append([day, S, I, R, X, Y])

    return series


def calculate_summary(series):
    # Input: the series list
    # Output: [peak I, peak day, final S, final I, final R]
    # If two days tie for the peak, the earlier day is kept.
    peak = series[0][2]
    peak_day = 0

    for row in series:
        if row[2] > peak:
            peak = row[2]
            peak_day = row[0]

    last = series[len(series) - 1]
    return [peak, peak_day, last[1], last[2], last[3]]


def reproduction_number(params):
    # Input: parameter list
    # Output: R = c * p * d * (S0 / N), the average number of people
    #         one infectious person infects at the start
    N = params[0]
    S0 = N - params[1] - params[5]
    return params[2] * params[3] * params[4] * S0 / N


def export_csv(series, filename):
    # Input: the series and a file name. Output: a CSV file.
    file = open(filename, "w", newline="")
    writer = csv.writer(file)
    writer.writerow(["day", "susceptible", "infectious", "recovered"])
    for row in series:
        writer.writerow([row[0], row[1], row[2], row[3]])
    file.close()
