#!/usr/bin/env python3
"""OS Resource Management Simulator - integrated Python/Bash capstone."""
from __future__ import annotations
import csv, json, os, platform, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Tuple

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
LOG = OUT / "activity.log"

def log(message: str) -> None:
    stamp = datetime.now().isoformat(timespec="seconds")
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"[{stamp}] {message}\n")

def read_int(prompt: str, minimum: int = 0) -> int:
    while True:
        try:
            value = int(input(prompt))
            if value < minimum:
                print(f"Enter a value >= {minimum}.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a whole number.")

def read_int_list(prompt: str, minimum: int = 0) -> List[int]:
    while True:
        raw = input(prompt).strip()
        try:
            values = [int(x.strip()) for x in raw.split(",") if x.strip()]
            if not values or any(x < minimum for x in values):
                raise ValueError
            return values
        except ValueError:
            print(f"Enter comma-separated integers (each >= {minimum}).")

def save_csv(filename: str, headers: List[str], rows: List[list]) -> Path:
    path = OUT / filename
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    log(f"CSV report generated: {filename}")
    return path

# ---------------- CPU scheduling ----------------
def schedule_fcfs(processes):
    order = sorted(processes, key=lambda p: (p["arrival"], p["pid"]))
    t, rows = 0, []
    for p in order:
        start = max(t, p["arrival"])
        finish = start + p["burst"]
        rows.append({**p, "start": start, "completion": finish,
                     "waiting": start-p["arrival"],
                     "turnaround": finish-p["arrival"]})
        t = finish
    return rows

def schedule_sjf(processes):
    pending = [dict(p) for p in processes]
    t, rows = 0, []
    while pending:
        ready = [p for p in pending if p["arrival"] <= t]
        if not ready:
            t = min(p["arrival"] for p in pending)
            ready = [p for p in pending if p["arrival"] <= t]
        p = min(ready, key=lambda x: (x["burst"], x["arrival"], x["pid"]))
        pending.remove(p)
        start, finish = t, t + p["burst"]
        rows.append({**p, "start": start, "completion": finish,
                     "waiting": start-p["arrival"],
                     "turnaround": finish-p["arrival"]})
        t = finish
    return rows

def schedule_priority(processes):
    pending = [dict(p) for p in processes]
    t, rows = 0, []
    while pending:
        ready = [p for p in pending if p["arrival"] <= t]
        if not ready:
            t = min(p["arrival"] for p in pending)
            ready = [p for p in pending if p["arrival"] <= t]
        p = min(ready, key=lambda x: (x["priority"], x["arrival"], x["pid"]))
        pending.remove(p)
        start, finish = t, t + p["burst"]
        rows.append({**p, "start": start, "completion": finish,
                     "waiting": start-p["arrival"],
                     "turnaround": finish-p["arrival"]})
        t = finish
    return rows

def schedule_rr(processes, quantum):
    remaining = {p["pid"]: p["burst"] for p in processes}
    by_pid = {p["pid"]: p for p in processes}
    arrivals = sorted(processes, key=lambda p: (p["arrival"], p["pid"]))
    queue, t, idx, rows, first_start = [], 0, 0, [], {}
    while idx < len(arrivals) or queue:
        if not queue and idx < len(arrivals) and t < arrivals[idx]["arrival"]:
            t = arrivals[idx]["arrival"]
        while idx < len(arrivals) and arrivals[idx]["arrival"] <= t:
            queue.append(arrivals[idx]["pid"]); idx += 1
        pid = queue.pop(0)
        p = by_pid[pid]
        first_start.setdefault(pid, t)
        run = min(quantum, remaining[pid])
        t += run
        remaining[pid] -= run
        while idx < len(arrivals) and arrivals[idx]["arrival"] <= t:
            queue.append(arrivals[idx]["pid"]); idx += 1
        if remaining[pid] > 0:
            queue.append(pid)
        else:
            rows.append({**p, "start": first_start[pid], "completion": t,
                         "waiting": t-p["arrival"]-p["burst"],
                         "turnaround": t-p["arrival"]})
    return sorted(rows, key=lambda r: r["pid"])

def cpu_module():
    print("\nCPU SCHEDULING")
    n = read_int("Number of processes: ", 1)
    processes = []
    for i in range(n):
        print(f"Process P{i+1}")
        arrival = read_int("  Arrival time: ")
        burst = read_int("  Burst time (>0): ", 1)
        priority = read_int("  Priority (smaller = higher): ")
        processes.append({"pid": f"P{i+1}", "arrival": arrival, "burst": burst, "priority": priority})
    quantum = read_int("Round Robin time quantum (>0): ", 1)
    algorithms = {
        "FCFS": schedule_fcfs(processes),
        "SJF (Non-preemptive)": schedule_sjf(processes),
        "Priority (Non-preemptive)": schedule_priority(processes),
        "Round Robin": schedule_rr(processes, quantum)
    }
    comparison, detail = [], []
    print("\nAlgorithm comparison (lower is better)")
    print(f"{'Algorithm':30} {'Avg waiting':>12} {'Avg turnaround':>16}")
    for name, rows in algorithms.items():
        aw = sum(r["waiting"] for r in rows)/n
        at = sum(r["turnaround"] for r in rows)/n
        comparison.append([name, round(aw, 2), round(at, 2)])
        print(f"{name:30} {aw:12.2f} {at:16.2f}")
        for r in rows:
            detail.append([name, r["pid"], r["arrival"], r["burst"], r["start"], r["completion"], r["waiting"], r["turnaround"]])
    save_csv("cpu_comparison.csv", ["Algorithm","Average waiting time","Average turnaround time"], comparison)
    save_csv("cpu_details.csv", ["Algorithm","Process","Arrival","Burst","First start","Completion","Waiting","Turnaround"], detail)
    log("CPU scheduling analysis completed")

# ---------------- Memory allocation ----------------
def allocate_memory(blocks, processes, method):
    free = list(blocks)
    result = []
    for i, size in enumerate(processes, 1):
        candidates = [j for j, b in enumerate(free) if b >= size]
        if not candidates:
            result.append([f"P{i}", size, "Not allocated", "-"])
            continue
        if method == "First Fit": idx = candidates[0]
        elif method == "Best Fit": idx = min(candidates, key=lambda j: free[j])
        else: idx = max(candidates, key=lambda j: free[j])
        remaining = free[idx] - size
        result.append([f"P{i}", size, f"Block {idx+1}", remaining])
        free[idx] = remaining
    return result, free

def memory_module():
    print("\nMEMORY ALLOCATION")
    blocks = read_int_list("Enter memory block sizes (comma-separated): ", 1)
    processes = read_int_list("Enter process sizes (comma-separated): ", 1)
    all_rows = []
    for method in ("First Fit", "Best Fit", "Worst Fit"):
        rows, remaining = allocate_memory(blocks, processes, method)
        print(f"\n{method}")
        print(f"{'Process':10}{'Size':>8}{'Allocation':>18}{'Block remainder':>20}")
        for row in rows:
            print(f"{row[0]:10}{row[1]:8}{row[2]:>18}{str(row[3]):>20}")
            all_rows.append([method] + row)
        print("Remaining block capacities:", remaining)
    save_csv("memory_allocation.csv", ["Algorithm","Process","Process size","Allocated block","Remainder"], all_rows)
    log("Memory allocation comparison completed")

# ---------------- Deadlock avoidance ----------------
def bankers_safety(total, allocation, maximum):
    n, m = len(allocation), len(total)
    need = [[maximum[i][j]-allocation[i][j] for j in range(m)] for i in range(n)]
    if any(x < 0 for row in need for x in row):
        raise ValueError("Maximum demand cannot be less than current allocation.")
    available = [total[j]-sum(allocation[i][j] for i in range(n)) for j in range(m)]
    if any(x < 0 for x in available):
        raise ValueError("Allocated resources exceed total resources.")
    work, finish, sequence = available[:], [False]*n, []
    changed = True
    while changed:
        changed = False
        for i in range(n):
            if not finish[i] and all(need[i][j] <= work[j] for j in range(m)):
                work = [work[j]+allocation[i][j] for j in range(m)]
                finish[i] = True; sequence.append(f"P{i}")
                changed = True
    return all(finish), sequence, available, need

def deadlock_module():
    print("\nBANKER'S ALGORITHM")
    n = read_int("Number of processes: ", 1)
    m = read_int("Number of resource types: ", 1)
    total = read_int_list(f"Total instances for {m} resource types: ", 0)
    if len(total) != m: print("Resource count mismatch."); return
    allocation, maximum = [], []
    for i in range(n):
        a = read_int_list(f"Allocation for P{i} ({m} values): ", 0)
        mx = read_int_list(f"Maximum demand for P{i} ({m} values): ", 0)
        if len(a) != m or len(mx) != m: print("Resource count mismatch."); return
        allocation.append(a); maximum.append(mx)
    try:
        safe, sequence, available, need = bankers_safety(total, allocation, maximum)
        print("Available:", available)
        print("Need matrix:", need)
        print("SAFE STATE" if safe else "UNSAFE STATE")
        print("Safe sequence:", " -> ".join(sequence) if safe else "No safe sequence exists.")
        save_csv("banker_need_matrix.csv", ["Process"]+[f"R{j}" for j in range(m)],
                 [[f"P{i}"]+need[i] for i in range(n)])
        log("Banker's safety analysis completed")
    except ValueError as e:
        print("Input error:", e)

# ---------------- Disk scheduling ----------------
def disk_order(requests, head, disk_size, algorithm):
    pending = requests[:]
    movement, order = 0, []
    current = head
    if algorithm == "FCFS":
        order = pending
    elif algorithm == "SSTF":
        while pending:
            nxt = min(pending, key=lambda x: abs(x-current))
            order.append(nxt); pending.remove(nxt); current = nxt
        current = head
    elif algorithm in ("SCAN", "C-SCAN"):
        left = sorted([x for x in pending if x < head], reverse=True)
        right = sorted([x for x in pending if x >= head])
        order = right + ([disk_size-1] + left if algorithm == "SCAN" else [disk_size-1, 0] + sorted([x for x in pending if x < head]))
    for track in order:
        movement += abs(track-current); current = track
    return order, movement

def disk_module():
    print("\nDISK SCHEDULING")
    disk_size = read_int("Disk size / number of tracks (>1): ", 2)
    head = read_int("Initial head position: ")
    if head >= disk_size: print("Head must be within disk range."); return
    requests = read_int_list("Request queue (comma-separated): ", 0)
    if any(x >= disk_size for x in requests): print("All requests must be within disk range."); return
    rows = []
    for alg in ("FCFS", "SSTF", "SCAN", "C-SCAN"):
        order, movement = disk_order(requests, head, disk_size, alg)
        print(f"{alg:8} order={order} | total head movement={movement}")
        rows.append([alg, " -> ".join(map(str, order)), movement])
    save_csv("disk_comparison.csv", ["Algorithm","Service order","Total head movement"], rows)
    log("Disk scheduling comparison completed")

def system_info():
    print("\nSYSTEM INFORMATION")
    print("OS:", platform.platform())
    print("Python:", sys.version.split()[0])
    print("Working directory:", ROOT)
    print("Bash available:", shutil.which("bash") or "Not found (optional)")
    print("Output directory:", OUT)
    log("System information viewed")
    # Bash integration: invoke the supplied shell script when Bash exists.
    bash = shutil.which("bash")
    script = ROOT / "scripts" / "system_report.sh"
    if bash and script.exists():
        result = subprocess.run([bash, str(script)], capture_output=True, text=True, check=False)
        if result.stdout: print("\nBash report:\n" + result.stdout.strip())
        if result.returncode != 0: print("Bash warning:", result.stderr.strip())

def show_menu():
    print("\n" + "="*58)
    print("       OS RESOURCE MANAGEMENT SIMULATOR")
    print("="*58)
    print("1. CPU Process Scheduling")
    print("2. Memory Allocation")
    print("3. Deadlock Avoidance (Banker's Algorithm)")
    print("4. Disk Scheduling")
    print("5. System Information + Bash Integration")
    print("6. View Generated Reports")
    print("0. Exit")

def list_reports():
    reports = sorted(OUT.glob("*"))
    print("\nGenerated output files:")
    if not reports: print("No reports yet.")
    for p in reports:
        if p.is_file(): print(f"- {p.name} ({p.stat().st_size} bytes)")
    log("Report list viewed")

def main():
    print("Welcome! This simulator demonstrates core OS resource-management algorithms.")
    log("Application started")
    actions = {"1": cpu_module, "2": memory_module, "3": deadlock_module,
               "4": disk_module, "5": system_info, "6": list_reports}
    while True:
        show_menu()
        choice = input("Select an option: ").strip()
        if choice == "0":
            log("Application exited")
            print("Thank you for using the simulator. Reports are in the outputs/ folder.")
            break
        action = actions.get(choice)
        if action:
            try: action()
            except (KeyboardInterrupt, EOFError):
                print("\nOperation cancelled.")
                log("Operation cancelled by user")
            except Exception as exc:
                print("An unexpected error occurred:", exc)
                log(f"ERROR: {type(exc).__name__}: {exc}")
        else:
            print("Invalid menu choice. Select 0-6.")

if __name__ == "__main__":
    main()
