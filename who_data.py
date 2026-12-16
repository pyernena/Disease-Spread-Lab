# who_data.py
# Reads the WHO COVID-19 test positivity data (data/who_positivity_2025.csv)
# and turns each region into a preset for the model.
#
# Source: WHO COVID-19 Epidemiological Update, Edition 177 (12 March 2025),
# Table 1: weekly SARS-CoV-2 percent test positivity, 6 Jan - 2 Feb 2025.
#
# How a preset is made:
#   1. Daily growth factor g = (last week / first week) ** (1 / 21)
#      (21 days between the first and last week)
#   2. In this model, infectious people change each day by a factor of
#      1 + c * p * (S / N) - 1 / d
#   3. Set those equal and solve for c:
#      c = (g - 1 + 1 / d) / (p * S0 / N)
#   So the model's infectious curve shrinks or grows at the same rate
#   as the WHO positivity did.

import csv

DATA_FILE = "data/who_positivity_2025.csv"

# Assumptions (not in the WHO report). The user can change them with sliders.
PRESET_POPULATION = 100000
PRESET_PROBABILITY = 0.05
PRESET_DAYS_INFECTIOUS = 7
PRESET_IMMUNE = 0


def load_who_data(filename):
    # Input: CSV file name
    # Output: dictionary {region: [positivity week 1, week 2, week 3, week 4]}
    data = {}
    file = open(filename, "r")
    reader = csv.reader(file)
    next(reader)  # skip the header row
    for row in reader:
        region = row[0]
        positivity = float(row[3])
        if region not in data:
            data[region] = []
        data[region].append(positivity)
    file.close()
    return data


def make_preset(weekly_positivity):
    # Input: list of 4 weekly positivity values (percent)
    # Output: parameter list [N, I0, c, p, d, R0]
    first = weekly_positivity[0]
    last = weekly_positivity[len(weekly_positivity) - 1]

    N = PRESET_POPULATION
    p = PRESET_PROBABILITY
    d = PRESET_DAYS_INFECTIOUS
    R0 = PRESET_IMMUNE

    # Assumption: test positivity is NOT the share of people infected
    # (only people who get tested are counted). This project uses
    # 1/10 of the positivity rate, e.g. 7.3% positivity -> 0.73% infectious.
    # This keeps the regions in the same order as the WHO data.
    I0 = int(N * first / 1000)
    S0 = N - I0 - R0

    g = (last / first) ** (1 / 21)
    c = (g - 1 + 1 / d) / (p * S0 / N)

    # round c to the slider step (0.01) and keep it from going negative
    c = round(c, 2)
    if c < 0:
        c = 0.0

    return [N, I0, c, p, d, R0]


def model_vs_who(series, weekly_positivity):
    # Inputs: model series and the 4 WHO weekly values
    # Output: [days, WHO percent of week 1, model percent of day 0]
    days = [0, 7, 14, 21]
    who = []
    model = []
    for i in range(len(days)):
        who.append(100 * weekly_positivity[i] / weekly_positivity[0])
        if series[0][2] > 0:
            model.append(100 * series[days[i]][2] / series[0][2])
        else:
            model.append(0)
    return [days, who, model]
