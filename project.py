import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
from collections import defaultdict

window = tk.Tk()
window.title("SRTF Scheduler")
window.geometry("600x400")
window.configure(bg="#EEF7FF")

def start_input():
    try:
        n = int(spinbox.get())
        if n <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error!", "Please enter a positive number of processes.")
        return

    window.destroy()
    show_input_form(n)

def show_input_form(n):
    form = tk.Tk()
    form.title("Enter processes")
    form.geometry("700x500")
    form.configure(bg="#EEF7FF")

    arrivals = []
    bursts = []

    tk.Label(form, text="Process", bg="#EEF7FF").grid(row=0, column=0)
    tk.Label(form, text="Arrival Time", bg="#EEF7FF").grid(row=0, column=1)
    tk.Label(form, text="Burst Time", bg="#EEF7FF").grid(row=0, column=2)

    for i in range(n):
        tk.Label(form, text=f"P{i+1}", bg="#EEF7FF").grid(row=i+1, column=0)
        a = tk.Entry(form)
        b = tk.Entry(form)
        a.grid(row=i+1, column=1)
        b.grid(row=i+1, column=2)
        arrivals.append(a)
        bursts.append(b)

    def calculate():
        try:
            at = [int(e.get()) for e in arrivals]
            bt = [int(e.get()) for e in bursts]

            if any(a < 0 for a in at) or any(b < 0 for b in bt):
                raise ValueError("Arrival Time and Burst Time must be positive integers.")

            srtf(at, bt)
            form.destroy()

        except ValueError as e:

            messagebox.showerror("Error!", str(e))
        except Exception as e:

            messagebox.showerror("Error!", "Please enter valid numbers.")

    tk.Button(form, text="Send", command=calculate, bg="#4D869C", fg="white").grid(row=n+1, column=1, pady=20)

def srtf(at, bt):
    n = len(at)
    rt = bt[:]
    wt = [0] * n
    tat = [0] * n
    response = [-1] * n
    complete = 0
    t = 0
    gantt = []

    while complete < n:
        idx = -1
        min_bt = float('inf')
        for i in range(n):
            if at[i] <= t and rt[i] > 0 and rt[i] < min_bt:
                min_bt = rt[i]
                idx = i

        if idx == -1:
            gantt.append("Idle")
            t += 1
            continue

        if response[idx] == -1:
            response[idx] = t - at[idx]

        rt[idx] -= 1
        gantt.append(f"P{idx+1}")

        if rt[idx] == 0:
            complete += 1
            finish = t + 1
            wt[idx] = finish - bt[idx] - at[idx]
            wt[idx] = max(wt[idx], 0)
            tat[idx] = wt[idx] + bt[idx]

        t += 1

    show_results(wt, tat, response, gantt)

def show_results(wt, tat, resp, gantt):
    n = len(wt)
    result = tk.Tk()
    result.title("Results")
    result.configure(bg="#EEF7FF")

    tk.Label(result, text="Process | WT | TAT | RT", bg="#EEF7FF").pack()
    for i in range(n):
        line = f"P{i+1}       {wt[i]}     {tat[i]}     {resp[i]}"
        tk.Label(result, text=line, bg="#EEF7FF").pack()

    avg_wt = sum(wt)/n
    avg_tat = sum(tat)/n
    avg_rt = sum(resp)/n
    tk.Label(result, text=f"\nAverage WT: {avg_wt:.2f}, TAT: {avg_tat:.2f}, RT: {avg_rt:.2f}", bg="#EEF7FF", fg="blue").pack()

    fig, gnt = plt.subplots(figsize=(10, 4))
    gnt.set_xlabel('Time')
    gnt.set_ylabel('Processes')

    timeline = defaultdict(list)
    start = 0
    for i in range(1, len(gantt)):
        if gantt[i] != gantt[i - 1]:
            timeline[gantt[i - 1]].append((start, i))
            start = i
    timeline[gantt[-1]].append((start, len(gantt)))

    yticks = []
    ylabels = []
    y = 1

    for proc, periods in sorted(timeline.items()):
        if proc == "Idle":
            continue
        yticks.append(y)
        ylabels.append(proc)
        for start, end in periods:
            gnt.broken_barh([(start, end - start)], (y - 0.4, 0.8), facecolors=('tab:blue'))
        y += 1

    gnt.set_yticks(yticks)
    gnt.set_yticklabels(ylabels)
    gnt.grid(True)
    plt.title("Gantt Chart (SRTF)")
    plt.tight_layout()
    plt.show()


tk.Label(window, text="Enter number of process:", bg="#EEF7FF", font=("Arial", 14)).pack(pady=20)

spinbox = tk.Spinbox(window, from_=1, to=20, width=5, font=("Arial", 14), state='readonly')
spinbox.pack(pady=10)

tk.Button(window, text="Submit", command=start_input, bg="#4D869C", fg="white", font=("Arial", 12)).pack(pady=20)

window.mainloop()
