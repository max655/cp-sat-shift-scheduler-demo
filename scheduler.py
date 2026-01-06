from ortools.sat.python import cp_model


def create_schedule(employees, shifts_per_day, days, max_shifts_per_week=5):
    """
    Create an employee shift schedule using OR-Tools CP-SAT solver.

    Args:
        employees (list): list of employee names
        shifts_per_day (int): number of shifts per day
        days (int): number of days to schedule
        max_shifts_per_week (int): maximum shifts per employee per week

    Returns:
        dict: keys = employee names, values = list of (day, shift) tuples
    """
    model = cp_model.CpModel()

    # Create boolean variables: shift[e,d,s] = 1 if employee e works day d, shift s
    shift = {}
    for e in range(len(employees)):
        for d in range(days):
            for s in range(shifts_per_day):
                shift[(e, d, s)] = model.NewBoolVar(f'shift_e{e}_d{d}_s{s}')

    # Each shift must be assigned to exactly one employee
    for d in range(days):
        for s in range(shifts_per_day):
            model.Add(sum(shift[(e, d, s)] for e in range(len(employees))) == 1)

    # Maximum shifts per employee per week
    for e in range(len(employees)):
        model.Add(sum(shift[(e, d, s)] for d in range(days) for s in range(shifts_per_day)) <= max_shifts_per_week)

    # Total shifts per employee
    total_shifts = [sum(shift[(e, d, s)] for d in range(days) for s in range(shifts_per_day))
                    for e in range(len(employees))]

    # Create variables for max and min shifts
    max_var = model.NewIntVar(0, days * shifts_per_day, 'max_shifts')
    min_var = model.NewIntVar(0, days * shifts_per_day, 'min_shifts')
    for t in total_shifts:
        model.Add(max_var >= t)
        model.Add(min_var <= t)

    # Minimize difference between max and min shifts (fairness)
    diff = model.NewIntVar(0, days * shifts_per_day, 'diff')
    model.Add(diff == max_var - min_var)
    model.Minimize(diff)

    # Solve the model
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
        schedule = {}
        for e in range(len(employees)):
            schedule[employees[e]] = []
            for d in range(days):
                for s in range(shifts_per_day):
                    # Only append if the variable is 1
                    if solver.Value(shift[(e, d, s)]) == 1:
                        schedule[employees[e]].append((d, s))  # guaranteed tuple (day, shift)
        return schedule
    else:
        return None
