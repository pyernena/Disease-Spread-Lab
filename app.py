# app.py
# The website. Run it with:   streamlit run app.py
# Streamlit turns this Python file into a web page with sliders and charts.
# All of the math is in sir_model.py; this file only shows it.

import streamlit as st
from sir_model import DAYS, check_parameters, simulate_sir, calculate_summary, reproduction_number
from who_data import DATA_FILE, load_who_data, make_preset, model_vs_who

st.set_page_config(page_title="Disease Spread Lab", layout="wide")
st.title("Disease Spread Lab: Interactive SIR Simulation")
st.caption("CSE 101 Barrett Honors Project. Educational model only, not a real prediction or medical advice.")

who = load_who_data(DATA_FILE)

# ----- Presets -----
preset_names = ["Classroom example"]
for region in who:
    preset_names.append("COVID-19 (WHO 2025): " + region)

st.sidebar.header("1. Pick a preset")
preset = st.sidebar.selectbox("Starting values", preset_names)

if preset == "Classroom example":
    start = [1000, 10, 5.0, 0.05, 7, 0]
    region = ""
else:
    region = preset.replace("COVID-19 (WHO 2025): ", "")
    start = make_preset(who[region])

# ----- Sliders (min to max for each value) -----
# The preset name is part of each key, so picking a new preset resets the sliders.
st.sidebar.header("2. Adjust the inputs")
N = st.sidebar.slider("Total population (N)", 1000, 1000000, start[0], step=1000, key="N" + preset)
I0 = st.sidebar.slider("Initially infectious people", 1, N - 1, min(start[1], N - 1), key="I0" + preset)
c = st.sidebar.slider("Contacts per infectious person per day (c)", 0.0, 30.0, float(start[2]), step=0.01, key="c" + preset)
p = st.sidebar.slider("Transmission probability per contact (p)", 0.0, 1.0, float(start[3]), step=0.01, key="p" + preset)
d = st.sidebar.slider("Average infectious period in days (d)", 1, 21, int(start[4]), key="d" + preset)
R0 = st.sidebar.slider("Initially immune people", 0, N - I0, min(start[5], N - I0), key="R0" + preset)

params = [N, I0, c, p, d, R0]
error = check_parameters(params)
if error != "":
    st.error(error)
    st.stop()

series = simulate_sir(params, DAYS)
summary = calculate_summary(series)

# ----- Results -----
col1, col2, col3, col4 = st.columns(4)
col1.metric("Peak infectious", f"{summary[0]:,.0f}")
col2.metric("Peak day", summary[1])
col3.metric("Final recovered", f"{summary[4]:,.0f}")
col4.metric("Starting R (c x p x d x S/N)", f"{reproduction_number(params):.2f}")

days = []
S_list = []
I_list = []
R_list = []
for row in series:
    days.append(row[0])
    S_list.append(row[1])
    I_list.append(row[2])
    R_list.append(row[3])

st.subheader("S, I and R over 120 days")
st.line_chart({"day": days, "Susceptible": S_list, "Infectious": I_list, "Recovered": R_list}, x="day")

# ----- Diagram of the equations -----
st.subheader("How the model works")
left, right = st.columns(2)

with left:
    st.graphviz_chart("""
    digraph {
        rankdir=LR;
        node [shape=box, style=rounded, fontsize=14];
        S [label="S\\nSusceptible"];
        I [label="I\\nInfectious"];
        R [label="R\\nRecovered"];
        S -> I [label="X = min(S, c·p·S·I/N)\\nnew infections"];
        I -> R [label="Y = min(I, I/d)\\nnew recoveries"];
    }
    """)

with right:
    st.latex(r"X = \min\left(S,\ \frac{c \cdot p \cdot S \cdot I}{N}\right)")
    st.latex(r"Y = \min\left(I,\ \frac{I}{d}\right)")
    st.latex(r"S' = S - X \qquad I' = I + X - Y \qquad R' = R + Y")

# ----- Equation inputs and outputs for any day -----
st.subheader("Equation inputs and outputs for one day")
day = st.slider("Pick a day", 0, DAYS - 1, 0)
today = series[day]
tomorrow = series[day + 1]

st.markdown(f"""
| | Inputs (start of day {day}) | Outputs |
|---|---|---|
| **New infections** | S = {today[1]:,.2f}, I = {today[2]:,.2f}, N = {N:,}, c = {c}, p = {p} | **X = {tomorrow[4]:,.2f}** |
| **New recoveries** | I = {today[2]:,.2f}, d = {d} | **Y = {tomorrow[5]:,.2f}** |
| **Next day** | S, I, R, X, Y | S' = {tomorrow[1]:,.2f}, I' = {tomorrow[2]:,.2f}, R' = {tomorrow[3]:,.2f} |
""")

# ----- Compare with WHO data -----
if region != "":
    st.subheader("Model vs. WHO data: " + region)
    st.write("Both lines start at 100% so the trends can be compared. "
             "WHO line = weekly test positivity (6 Jan - 2 Feb 2025). "
             "Model line = infectious people.")
    result = model_vs_who(series, who[region])
    st.line_chart({"day": result[0], "WHO positivity (% of week 1)": result[1],
                   "Model infectious (% of day 0)": result[2]}, x="day")
    st.caption("Source: WHO COVID-19 Epidemiological Update, Edition 177, Table 1. "
               "Assumed by this project, not by WHO: population 100,000, p = 0.05, d = 7, "
               "starting infectious = week-1 positivity / 10 of N. c is calculated so the model trend matches.")

# ----- Scenario comparison -----
st.subheader("Compare two scenarios (change one value)")
options = ["Contacts (c)", "Probability (p)", "Infectious days (d)"]
choice = st.selectbox("Value to change", options)

if choice == "Contacts (c)":
    index = 2
    new_value = st.slider("New contacts", 0.0, 30.0, c, step=0.01)
elif choice == "Probability (p)":
    index = 3
    new_value = st.slider("New probability", 0.0, 1.0, p, step=0.01)
else:
    index = 4
    new_value = st.slider("New infectious days", 1, 21, d)

changed = params.copy()
changed[index] = new_value
series_b = simulate_sir(changed, DAYS)
summary_b = calculate_summary(series_b)

I_b = []
for row in series_b:
    I_b.append(row[2])

st.line_chart({"day": days, "Scenario A (current)": I_list, "Scenario B (changed)": I_b}, x="day")
st.write(f"Scenario A: peak {summary[0]:,.0f} infectious on day {summary[1]}")
st.write(f"Scenario B: peak {summary_b[0]:,.0f} infectious on day {summary_b[1]}")

# ----- Download -----
csv_text = "day,susceptible,infectious,recovered\n"
for row in series:
    csv_text = csv_text + f"{row[0]},{row[1]:.6f},{row[2]:.6f},{row[3]:.6f}\n"
st.download_button("Download results as CSV", csv_text, "sir_results.csv")
