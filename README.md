# OS Resource Management Simulator
**Capstone project | Integrated Python + Bash application**

## 1. Overview
A menu-driven educational simulator for core operating-system resource-management techniques. Python implements algorithms and produces CSV evidence; Bash supplies system details and a shell-based launcher.

## 2. Modules
1. **CPU scheduling:** FCFS, non-preemptive SJF, non-preemptive Priority (smaller number means higher priority), and Round Robin. Reports average waiting and turnaround time.
2. **Memory allocation:** First Fit, Best Fit and Worst Fit. Reports allocation and remaining block capacity.
3. **Deadlock avoidance:** Banker's safety algorithm. Calculates Available and Need matrices and reports a safe sequence or unsafe state.
4. **Disk scheduling:** FCFS, SSTF, SCAN and C-SCAN. Reports service order and total head movement. SCAN/C-SCAN move toward higher-numbered tracks first.
5. **Reporting and Bash integration:** CSV output, activity log, system information, and Bash helper script.

## 3. Requirements
- Python 3.9 or newer (standard library only)
- Bash (optional for the Bash system report; available on Linux/macOS and through Git Bash or WSL on Windows)
- VS Code recommended

## 4. Run the application
### Windows
1. Extract the ZIP.
2. Open the extracted `os_resource_management_capstone` folder in VS Code.
3. Open Terminal > New Terminal.
4. Run `py main.py` (or `python main.py`).

Optional Bash integration on Windows: install Git for Windows and run the app from Git Bash, or use WSL. The Python application still works without Bash.

### Linux / macOS
```bash
chmod +x run.sh scripts/system_report.sh
./run.sh
```
Or run `python3 main.py`.

## 5. Test
From the project folder:
```bash
python -m unittest discover -s tests -v
```
All tests use Python's built-in `unittest`; no pip packages are required.

## 6. Output evidence
After running modules, inspect `outputs/`:
- `cpu_comparison.csv`, `cpu_details.csv`
- `memory_allocation.csv`
- `banker_need_matrix.csv`
- `disk_comparison.csv`
- `activity.log`

## 7. Sample datasets
### CPU
Processes: P1=(arrival 0, burst 5, priority 2), P2=(1,3,1), P3=(2,1,3); Round Robin quantum=2.
Expected FCFS completion times: P1=5, P2=8, P3=9. Average waiting=3.33; average turnaround=6.33.

### Memory
Blocks: `100,500,200,300,600`; processes: `212,417,112,426`.

### Banker's algorithm
Total resources: `10,5,7`
Allocation:
```
0,1,0
2,0,0
3,0,2
2,1,1
0,0,2
```
Maximum:
```
7,5,3
3,2,2
9,0,2
2,2,2
4,3,3
```
This is a classic safe-state example. One valid safe sequence is P1 -> P3 -> P4 -> P0 -> P2.

### Disk
Disk size=200, initial head=50, queue=`82,170,43,140,24,16,190`.

## 8. Algorithm notes and limitations
- CPU SJF and Priority are non-preemptive. Priority ties are broken by arrival time and then process ID.
- Round Robin is arrival-aware and uses a FIFO ready queue.
- Memory allocation models variable-sized free blocks by reducing the chosen block's remaining capacity; it does not model physical fragmentation/compaction.
- Banker's algorithm assumes declared maximum claims are valid and resource instances are interchangeable within each type.
- SCAN and C-SCAN assume the head initially moves toward higher track numbers.
- This is a simulator for learning and comparison, not a kernel-level resource manager.

## 9. Suggested demonstration
1. Show the menu and system/Bash report.
2. Run CPU sample and open `cpu_comparison.csv`.
3. Run all memory strategies with the same dataset.
4. Demonstrate the safe Banker's dataset and then an unsafe small dataset.
5. Run disk scheduling and compare head movement.
6. Show generated CSV files and `activity.log`.
7. Run the unit tests.

## 10. Academic integrity / customization
Understand each algorithm and personalize the report with your own screenshots, test observations, course details and explanation. Do not claim that the simulator changes real OS scheduling or allocates actual RAM/disk blocks.
