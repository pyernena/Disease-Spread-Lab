# cli.py
# Terminal version of the simulation (the original project plan).
# Run it with:   python cli.py

from sir_model import DAYS, check_parameters, simulate_sir, calculate_summary, export_csv


def get_parameters():
    # Asks for the six inputs. Repeats until they are valid.
    # Output: list [N, I0, c, p, d, R0]
    error = "start"
    while error != "":
        N = int(input("Total population: "))
        I0 = int(input("Initially infectious people: "))
        c = float(input("Contacts per infectious person per day: "))
        p = float(input("Transmission probability per contact (0 to 1): "))
        d = float(input("Average infectious period in days: "))
        R0 = int(input("Initially immune people: "))

        params = [N, I0, c, p, d, R0]
        error = check_parameters(params)
        if error != "":
            print(error)
            print("Please enter all six values again.")
            print()
    return params


def print_results(series, summary):
    print()
    print("Day    Susceptible    Infectious    Recovered")
    for row in series:
        print(f"{row[0]:<6} {row[1]:<14.2f} {row[2]:<13.2f} {row[3]:.2f}")
    print()
    print(f"Peak infectious: {summary[0]:.2f} on day {summary[1]}")
    print(f"Final susceptible: {summary[2]:.2f}")
    print(f"Final infectious: {summary[3]:.2f}")
    print(f"Final recovered: {summary[4]:.2f}")


def compare_scenarios(params, index, new_value):
    # Runs the scenario twice, changing only one value.
    # index: 2 = contacts, 3 = probability, 4 = infectious days
    changed = params.copy()
    changed[index] = new_value

    summary_a = calculate_summary(simulate_sir(params, DAYS))
    summary_b = calculate_summary(simulate_sir(changed, DAYS))

    print()
    print(f"Scenario A: value = {params[index]}, peak = {summary_a[0]:.2f} on day {summary_a[1]}")
    print(f"Scenario B: value = {new_value}, peak = {summary_b[0]:.2f} on day {summary_b[1]}")


def main():
    print("Disease Spread Lab - SIR Simulation")
    print("For learning only, not a real prediction.")
    params = []
    choice = ""

    while choice != "3":
        print()
        print("1) Run a simulation")
        print("2) Compare two scenarios")
        print("3) Quit")
        choice = input("Choose: ")

        if choice == "1":
            params = get_parameters()
            series = simulate_sir(params, DAYS)
            summary = calculate_summary(series)
            print_results(series, summary)
            filename = input("CSV file name: ")
            export_csv(series, filename)
            print("Saved to", filename)

        elif choice == "2":
            if len(params) == 0:
                print("Enter the starting scenario first.")
                params = get_parameters()
            print("2) contacts   3) probability   4) infectious days")
            index = int(input("Which one to change? "))
            if index < 2 or index > 4:
                print("Pick 2, 3, or 4.")
            else:
                new_value = float(input("New value: "))
                changed = params.copy()
                changed[index] = new_value
                error = check_parameters(changed)
                if error == "":
                    compare_scenarios(params, index, new_value)
                else:
                    print(error)

        elif choice != "3":
            print("Pick 1, 2, or 3.")

    print("Goodbye.")


main()
