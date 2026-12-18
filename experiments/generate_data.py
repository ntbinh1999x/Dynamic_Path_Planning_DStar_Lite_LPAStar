"""Reproducible paired scenarios. Never use algorithm outcomes to generate inputs."""
from dataclasses import dataclass
import random
from core.grid import GridMap

@dataclass(frozen=True)
class Scenario:
    n:int
    density:float
    events:int
    seed:int
    blocked:tuple
    changes:tuple  # (tick, cell): toggle actual obstacle; skip active robot cell in moving mode.
    @property
    def id(self):return f"N{self.n}_D{int(self.density*100)}_E{self.events}_S{self.seed}"

def generate(n,density,events,seed):
    rng=random.Random(seed); grid=GridMap(n,n)
    choices=[u for u in grid.nodes if u not in (grid.start,grid.goal)]
    blocked=tuple(sorted(rng.sample(choices,round(density*len(choices)))))
    # Each event is on a distinct tick, occurs within the first n ticks (~).
    cells=rng.sample(choices,events)
    changes=tuple((1+i*max(1,n//events),u) for i,u in enumerate(cells))
    return Scenario(n,density,events,seed,blocked,changes)
