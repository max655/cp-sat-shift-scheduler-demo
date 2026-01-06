import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scheduler import create_schedule

# Parameters
employees = ["Alice", "Bob", "Charlie", "David"]
days = 7
shifts_per_day = 2

# Create the schedule
schedule = create_schedule(employees, shifts_per_day, days)
if schedule is None:
    print("No solution found!")
else:
    # Prepare a DataFrame for visualization
    data = pd.DataFrame(0, index=employees, columns=[f"Day {i + 1}" for i in range(days)])

    # Fill DataFrame with the number of shifts per day
    for e, shifts_list in schedule.items():
        for shift_entry in shifts_list:
            # Ensure we have exactly a tuple of 2 values
            if isinstance(shift_entry, (list, tuple)) and len(shift_entry) == 2:
                day, shift_num = shift_entry
                data.loc[e, f"Day {day + 1}"] += 1
            else:
                print(f"Warning: unexpected entry format for {e}: {shift_entry}")

    print("Employee Shift Schedule Table:")
    print(data)

    # Visualization using heatmap
    plt.figure(figsize=(10, 4))
    sns.heatmap(data, annot=True, cbar=True, cmap="YlGnBu", linewidths=0.5, linecolor='gray')
    plt.title("Employee Shift Schedule")
    plt.show()
