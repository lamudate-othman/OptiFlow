import unittest
import random
from itertools import permutations
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import tempfile
import csv
from optimizer import EXAMPLE, SETUPS, schedule, optimize, johnson
from ui import FlowShopApp


def cell(x):
    return SimpleNamespace(get=lambda:str(x))


def example():
    return SimpleNamespace(count=cell(4),setup=cell(True),
        jobs=[[cell(v) for v in row] for row in EXAMPLE],
        matrices=[[[cell(v) for v in row] for row in mat] for mat in SETUPS])


class Tests(unittest.TestCase):
    def setUp(self):
        self.j,self.m = FlowShopApp.read_inputs(example())

    def test_johnson(self):
        self.assertEqual(schedule(self.j)[1],24)
        self.assertEqual(schedule(johnson(self.j))[1],23)
        rng = random.Random(17)
        for n in range(2,8):
            for trial in range(10):
                jobs = [(i,rng.randint(1,10),rng.randint(1,10)) for i in range(n)]
                self.assertEqual(schedule(johnson(jobs))[1],
                                 min(schedule(p)[1] for p in permutations(jobs)))

    def test_sdst(self):
        self.assertEqual(schedule(self.j,self.m)[1],35)
        self.assertEqual(schedule(johnson(self.j),self.m)[1],31)
        best = optimize(self.j,self.m)[0]
        self.assertEqual(schedule(best,self.m),([
            ('J1',(0,0,4),(4,4,11)), ('J3',(4,6,8),(11,12,17)),
            ('J4',(8,10,18),(18,22,26)), ('J2',(18,19,25),(26,27,30))],30))
        self.assertEqual(sum(schedule(p,self.m)[1]==30 for p in permutations(self.j)),1)

    def test_limits(self):
        jobs = [(str(i),1,1) for i in range(8)]
        z = {(a[0],b[0]):0 for a in jobs for b in jobs}
        self.assertEqual(schedule(optimize(jobs,[z,z])[0])[1],9)
        for data in (jobs[:1],jobs+jobs):
            self.assertRaises(ValueError,optimize,data)

    def test_inputs(self):
        for x in (0,-1,'abc',''):
            f = example()
            f.jobs[0][0] = cell(x)
            self.assertRaises(ValueError,FlowShopApp.read_inputs,f)
        f = example()
        f.matrices[0][1][2] = cell(-1)
        self.assertRaises(ValueError,FlowShopApp.read_inputs,f)
        f.setup=cell('')
        self.assertIsNone(FlowShopApp.read_inputs(f)[1])

    def test_csv(self):
        plans = [schedule(p,self.m) for p in (self.j,optimize(self.j,self.m)[0])]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'test.csv'
            with patch('ui.filedialog.asksaveasfilename',return_value=str(path)):
                FlowShopApp.export(SimpleNamespace(plans=plans))
            with path.open(encoding='utf-8-sig') as f:
                rows=list(csv.reader(f,delimiter=';'))
            self.assertEqual(len(rows),17)
            self.assertEqual(rows[-1],['Optimal','J2','M2','26','27','30','30'])


    def test_td2(self):
        from optimizer import compare_td2
        expected = [
            ('Johnson','172486539',[5,11,18,25,34,41,47,54,58],58,293,142),
            ('LPT','865432791',[17,24,31,38,44,52,58,61,64],64,389,217),
            ('EDD','817369245',[17,20,26,30,38,41,48,55,61],61,336,164)]
        actual = [(r,''.join(a[1] for a,b,c in ops),[c[2] for a,b,c in ops],end,tft,tt)
                  for r,ops,end,tft,tt in compare_td2()]
        self.assertEqual(actual,expected)


if __name__ == '__main__':
    unittest.main()
