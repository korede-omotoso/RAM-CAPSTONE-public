
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def plot_spice_results(csv_file, analysis_type):
    
    df = pd.read_csv(csv_file)
    
    df.columns = df.columns.str.strip()

    x = pd.to_numeric(df.iloc[:, 0])
    variables = df.columns[1:]

    if analysis_type == ".ac":
        # AC results contain complex values
        fig, (ax1, ax2) = plt.subplots(2, 1)

        for name in variables:
            values = df[name].apply(
                lambda v: complex(str(v).strip())
            ).to_numpy()

            magnitude = np.abs(values)
            phase = np.angle(values, deg=True)

            ax1.plot(x, magnitude, label=name)
            ax2.plot(x, phase, label=name)

        ax1.set_ylabel("Magnitude")
        ax2.set_ylabel("Phase (degrees)")
        ax2.set_xlabel("Frequency (Hz)")

        for ax in (ax1, ax2):
            ax.grid(True)
            ax.legend()

    elif analysis_type in (".dc", ".tran"):
        fig, ax = plt.subplots()

        for name in variables:
            y = pd.to_numeric(df[name], errors="coerce")
            ax.plot(x, y, label=name)

        if analysis_type == ".tran":
            ax.set_xlabel("Time (s)")
        else:
            ax.set_xlabel("Swept Source Value")

        ax.set_ylabel("Voltage (V) / Current (A)")
        ax.grid(True)
        ax.legend()

    else:
        
        raise ValueError(f"Unsupported analysis type: {analysis_type}")

    plt.tight_layout()
    plt.show()