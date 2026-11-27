import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import unittest
from main import schedule_fcfs, schedule_sjf, schedule_priority, schedule_rr
from main import allocate_memory, bankers_safety, disk_order

class AlgorithmTests(unittest.TestCase):
    def setUp(self):
        self.p = [
            {"pid":"P1","arrival":0,"burst":5,"priority":2},
            {"pid":"P2","arrival":1,"burst":3,"priority":1},
            {"pid":"P3","arrival":2,"burst":1,"priority":3},
        ]

    def test_fcfs(self):
        rows = schedule_fcfs(self.p)
        self.assertEqual([r["completion"] for r in rows], [5,8,9])
        self.assertEqual([r["waiting"] for r in rows], [0,4,6])

    def test_sjf(self):
        rows = schedule_sjf(self.p)
        self.assertEqual([r["pid"] for r in rows], ["P1","P3","P2"])

    def test_priority(self):
        rows = schedule_priority(self.p)
        self.assertEqual([r["pid"] for r in rows], ["P1","P2","P3"])

    def test_round_robin(self):
        rows = schedule_rr(self.p, 2)
        self.assertEqual(len(rows), 3)
        self.assertEqual(sorted(r["turnaround"] for r in rows), [3,7,9])

    def test_memory(self):
        rows, remaining = allocate_memory([100,500,200], [180,90], "Best Fit")
        self.assertEqual(rows[0][2], "Block 3")
        self.assertEqual(rows[1][2], "Block 1")

    def test_banker_safe(self):
        safe, seq, available, need = bankers_safety(
            [10,5,7], [[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]],
            [[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]])
        self.assertTrue(safe)
        self.assertEqual(len(seq), 5)

    def test_banker_unsafe(self):
        safe, *_ = bankers_safety([3], [[1],[1]], [[3],[3]])
        self.assertFalse(safe)

    def test_disk_fcfs(self):
        order, movement = disk_order([82,170,43], 50, 200, "FCFS")
        self.assertEqual(order, [82,170,43])
        self.assertEqual(movement, 247)

if __name__ == "__main__":
    unittest.main()
