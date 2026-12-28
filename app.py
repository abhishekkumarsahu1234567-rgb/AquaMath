from flask import Flask, render_template, request
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sympy import symbols, Eq, solve
import os

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    table = None
    error = None

    if request.method == "POST":
        try:
            pipe_a = float(request.form["pipe_a"])
            pipe_b = float(request.form["pipe_b"])
            tank_capacity = float(request.form["capacity"])

            if pipe_a <= 0 or pipe_b <= 0 or tank_capacity <= 0:
                raise ValueError

            # Solve the reciprocal equation with SymPy.
            T = symbols("T")
            equation = Eq(1 / T, 1 / pipe_a + 1 / pipe_b)
            total_time = float(solve(equation, T)[0])

            # Calculate individual and combined filling rates.
            rate_a = 1 / pipe_a
            rate_b = 1 / pipe_b
            combined_rate = rate_a + rate_b

            # Generate tank-filling simulation points with NumPy.
            time_values = np.linspace(0, total_time, 100)
            progress = (time_values / total_time) * 100
            water_values = (progress / 100) * tank_capacity

            # Build a results table with Pandas.
            df = pd.DataFrame({
                "Pipe": ["Pipe A", "Pipe B", "Both Pipes"],
                "Filling Time (Hours)": [pipe_a, pipe_b, total_time],
                "Filling Rate (% per hour)": [
                    rate_a * 100, rate_b * 100, combined_rate * 100
                ]
            })
            table = df.round(2).to_html(
                index=False, classes="result-table", border=0
            )

            # Save the graph for the HTML page.
            os.makedirs("static", exist_ok=True)
            plt.figure(figsize=(8, 4))
            plt.plot(time_values, water_values, linewidth=3, label="Water level")
            plt.xlabel("Time (Hours)")
            plt.ylabel("Water in Tank (Litres)")
            plt.title("Water Tank Filling Progress")
            plt.grid(True, alpha=0.3)
            plt.legend()
            plt.tight_layout()
            plt.savefig("static/progress.png", dpi=150)
            plt.close()

            result = {
                "time": round(total_time, 2),
                "hours": int(total_time),
                "minutes": round((total_time - int(total_time)) * 60),
                "capacity": tank_capacity,
                "rate": round(combined_rate * 100, 2)
            }

        except (ValueError, TypeError, ZeroDivisionError):
            error = "Please enter valid positive numbers."

    return render_template("index.html", result=result, table=table, error=error)


if __name__ == "__main__":
    app.run(debug=True)
