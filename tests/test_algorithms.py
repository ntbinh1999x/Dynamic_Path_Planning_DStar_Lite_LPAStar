import unittest
import random
from math import inf
from core.grid import GridMap,bfs_distance
from core.heuristic import manhattan
from core.priority_queue import PriorityQueue,INF_KEY
from algorithms.dstar_lite import DStarLite
from algorithms.lpa_star import LPAStar
from simulation.robot import Simulator
from experiments.generate_data import generate
from experiments.benchmark import measure,validate

def sequence(a):
    names=[]
    while a.pending():
        names.append(a.grid.name(a.step()["node"]))
    return names

class AlgorithmTests(unittest.TestCase):
    def test_grid_and_cost(self):
        g=GridMap(); self.assertEqual(len(g.nodes),15)
        self.assertEqual([g.name(u) for u in g.neighbors((2,1))],["A","C","I","M"])
        g.set_blocked((3,1)); self.assertEqual(g.cost((2,1),(3,1)),inf)
        self.assertEqual(g.cost((3,1),(2,1)),inf)
        self.assertEqual(manhattan((0,1),(2,1)),2)
    def test_priority_queue(self):
        q=PriorityQueue(); q.put("B",(4,2)); q.put("A",(4,2))
        self.assertEqual(q.pop(),("A",(4,2)))
        q.put("B",(6,3)); self.assertEqual(q.top_key(),(6,3))
        q.remove("B"); self.assertEqual(q.top_key(),INF_KEY)
    def test_dstar_v5(self):
        a=DStarLite(GridMap(),trace=True)
        self.assertEqual(sequence(a),list("GCBAS"))
        self.assertEqual(a.g[a.start],4); self.assertEqual(a.g[(4,2)],inf)
        a.move_start((1,1)); a.move_start((2,1))
        self.assertEqual(a.km,0); a.change_cells({(3,1):True})
        self.assertEqual(a.km,2); self.assertEqual(a.key((0,2)),(10,5))
        self.assertEqual(a.key((4,2)),(6,1))
        self.assertEqual(sequence(a),list("CBOPJN A I M B".replace(" ","")))
        self.assertEqual(a.path(),[(2,1),(2,2),(3,2),(4,2),(4,1)])
        validate(a,a.path())
    def test_lpa_v5(self):
        a=LPAStar(GridMap(),trace=True)
        self.assertEqual(sequence(a),list("SABCG")); self.assertEqual(a.distance(),4)
        a.change_cells({(3,1):True})
        self.assertEqual(sequence(a),list("CGFKHLIMJNOPG"))
        self.assertEqual(a.path(),[(0,1),(0,2),(1,2),(2,2),(3,2),(4,2),(4,1)])
        validate(a,a.path())
    def test_unreachable_then_restore(self):
        for cls in (DStarLite,LPAStar):
            a=cls(GridMap())
            a.compute_shortest_path()
            a.change_cells({(2,y):True for y in range(3)})
            a.compute_shortest_path(); self.assertEqual(a.distance(),inf);self.assertEqual(a.path(),[])
            a.change_cells({(2,0):False});a.compute_shortest_path();validate(a,a.path());self.assertEqual(a.distance(),6)
            a.change_cells({(2,1):False});a.compute_shortest_path();validate(a,a.path());self.assertEqual(a.distance(),4)
    def test_random_fixed_repair(self):
        for seed in range(35):
            sc=generate(12,0.25,12,seed)
            for cls in (DStarLite,LPAStar):
                a=cls(GridMap(12,12,sc.blocked))
                a.compute_shortest_path();validate(a,a.path())
                for _,u in sc.changes:
                    a.change_cells({u:u not in a.grid.blocked});a.compute_shortest_path();validate(a,a.path())
    def test_random_moving_dstar(self):
        for seed in range(30):
            rng=random.Random(seed); grid=GridMap(10,10); a=DStarLite(grid); a.compute_shortest_path()
            for _ in range(25):
                path=a.path();validate(a,path)
                if len(path)>1:a.move_start(path[1])
                choices=[u for u in grid.nodes if u not in (a.start,a.goal)]
                u=rng.choice(choices);a.change_cells({u:u not in grid.blocked})
                a.compute_shortest_path();validate(a,a.path())
    def test_guided_simulation(self):
        for algo in ("D* Lite","LPA*"):
            s=Simulator(algo)
            for _ in range(100):
                if not s.step():break
            self.assertTrue(s.obstacle_done)
            self.assertEqual(s.search.pops,15 if algo=="D* Lite" else 18)
            self.assertEqual(s.search.distance(),0 if algo=="D* Lite" else 6)
            self.assertEqual(len(s.walk)-1,6 if algo=="D* Lite" else 0)
    def test_benchmark_protocol(self):
        for seed in range(5):
            sc=generate(12,.2,5,seed)
            for mode in ("fixed","moving"):
                for algo in ("D* Lite","LPA*"):
                    row=measure(sc,algo,mode)
                    self.assertEqual(row["seed"],seed);self.assertGreaterEqual(row["total_planning_ms"],0)

if __name__=="__main__":unittest.main()
