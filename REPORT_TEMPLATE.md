# Project Report: OS Resource Management Simulator

**Student:** [Your name]  
**Course / Section:** [Fill in]  
**Submission date:** [Fill in]

## Abstract
This project implements an integrated, menu-driven operating-system resource-management simulator using Python with Bash integration. It demonstrates CPU scheduling, memory allocation, deadlock avoidance and disk scheduling, then exports results as CSV files and records user activity in a log.

## 1. Problem statement
Operating systems coordinate CPU time, memory, processes and storage devices. This project provides a safe environment to simulate common resource-management algorithms and compare their results using measurable metrics.

## 2. Objectives
- Implement multiple OS algorithms in reusable Python functions.
- Integrate Python with Bash for system-level information and launching.
- Validate user input and handle invalid values.
- Compare algorithm performance using numerical metrics.
- Produce reproducible CSV reports, logs and test evidence.

## 3. System design
**Architecture:** User menu -> Python modules -> algorithm functions -> CSV reports / activity log. The system-information module optionally invokes `scripts/system_report.sh` through Python's subprocess interface.

**Data structures:** Lists and dictionaries represent processes, memory blocks, resource matrices and disk requests. CSV files preserve experiment results.

## 4. Algorithms
### CPU scheduling
Describe FCFS, non-preemptive SJF, non-preemptive Priority and Round Robin. Define:
- Waiting time = turnaround time - burst time
- Turnaround time = completion time - arrival time
- Average metric = sum of process metric / number of processes

### Memory allocation
Explain First Fit, Best Fit and Worst Fit and compare the chosen block and remaining capacity.

### Deadlock avoidance
Explain Available, Allocation, Maximum, Need = Maximum - Allocation, and the safety test. State whether the sample is safe and record the safe sequence from the run.

### Disk scheduling
Explain FCFS, SSTF, SCAN and C-SCAN. Total head movement is the sum of absolute differences between consecutive head positions.

## 5. Testing
Run `python -m unittest discover -s tests -v`. Insert terminal screenshot and summarize pass/fail counts. Also test invalid menu choice, negative values, mismatched resource-vector lengths, impossible maximum claims and out-of-range disk tracks.

## 6. Results and observations
Insert screenshots and copy actual values from generated CSV files. Compare:
- CPU: average waiting and turnaround time.
- Memory: allocation success and leftover capacity.
- Deadlock: safe/unsafe result and safe sequence.
- Disk: total head movement.

Do not invent results; use values from your own execution.

## 7. Limitations
The simulator models algorithms rather than controlling the real operating system. CPU SJF/Priority are non-preemptive; memory allocation is simplified; SCAN variants use an upward initial direction.

## 8. Conclusion
Summarize what was implemented, what comparisons showed in your experiments, and what you learned about OS resource management.

## 9. Future scope
Possible extensions include preemptive scheduling, graphical charts, paging/page replacement, file allocation strategies and configurable SCAN direction.
