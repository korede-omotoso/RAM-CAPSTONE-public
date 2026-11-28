import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os


def find_csv_file(csv_file):
    if os.path.isfile(csv_file):
        return csv_file

    filename = os.path.basename(csv_file)

    for root, _, files in os.walk(os.getcwd()):
        if filename in files:
            return os.path.join(root, filename)

    raise FileNotFoundError(
        f"{csv_file!r} was not found under the current directory "
        f"{os.getcwd()!r}"
    )


def plot_spice_results(csv_file, analysis_type):
    csv_file = find_csv_file(csv_file)

    df = pd.read_csv(csv_file)
    df.columns = df.columns.str.strip()

    # First column contains time, frequency, or source value
    x = pd.to_numeric(df.iloc[:, 0], errors="coerce")
    variables = df.columns[1:]

    # Separate voltage and current columns
    voltage_columns = []
    current_columns = []

    for name in variables:
        if name.strip().endswith("(V)"):
            voltage_columns.append(name)

        elif name.strip().endswith("(A)"):
            current_columns.append(name)

    # Determine x-axis label
    if analysis_type == ".tran":
        x_label = "Time (s)"
    elif analysis_type == ".dc":
        x_label = "Swept Source Value"
    elif analysis_type == ".ac":
        x_label = "Frequency (Hz)"
    else:
        raise ValueError("Unsupported analysis type")

    # Function for plotting each category
    def plot_category(columns, category, unit):

        if not columns:
            print(f"No {category.lower()} data found.")
            return

        if analysis_type == ".ac":

            # AC analysis: magnitude and phase
            fig, (ax1, ax2) = plt.subplots(
                2, 1, figsize=(10, 8)
            )

            for name in columns:
                values = df[name].apply(
                    lambda v: complex(str(v).strip())
                ).to_numpy()

                magnitude = np.abs(values)
                phase = np.angle(values, deg=True)

                ax1.plot(x, magnitude, label=name)
                ax2.plot(x, phase, label=name)

            ax1.set_title(f"{category} Magnitude")
            ax1.set_ylabel(f"Magnitude ({unit})")

            ax2.set_title(f"{category} Phase")
            ax2.set_ylabel("Phase (degrees)")
            ax2.set_xlabel(x_label)

            for ax in (ax1, ax2):
                ax.grid(True)
                ax.legend()

        else:

            # DC and transient analysis
            fig, ax = plt.subplots(figsize=(10, 6))

            for name in columns:
                y = pd.to_numeric(
                    df[name], errors="coerce"
                )

                ax.plot(x, y, label=name)

            ax.set_title(f"{category} vs {x_label}")
            ax.set_xlabel(x_label)
            ax.set_ylabel(f"{category} ({unit})")

            ax.grid(True)
            ax.legend()

        plt.tight_layout()

    # Generate voltage graph
    plot_category(
        voltage_columns,
        "Voltage",
        "V"
    )

    # Generate current graph
    plot_category(
        current_columns,
        "Current",
        "A"
    )

    # Display both graphs
    plt.show()


# Test plots
# plot_spice_results("AC_Circuit_P69.csv", ".ac")
# plot_spice_results("DC_mutual_test.csv", ".dc")
# plot_spice_results("tran_resy_diode_sin.csv", ".tran")
