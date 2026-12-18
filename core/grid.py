"""Shared undirected four-neighbour grid; coordinate (x,y), y increases upwards."""
from math import inf
from collections import deque

DEMO_NAMES = {(x,y): ch for y,row in enumerate(("KLMNO","SABCG","FHIJP")) for x,ch in enumerate(row)}

class GridMap:
    def __init__(self, width=5, height=3, blocked=()):
        if width < 2 or height < 2:
            raise ValueError("Grid dimensions must be >= 2")
        self.width, self.height = width, height
        self.nodes = tuple((x,y) for y in range(height) for x in range(width))
        self.blocked = set(blocked)
        if not self.blocked <= set(self.nodes):
            raise ValueError("Obstacle out of bounds")
        self.start, self.goal = ((0,1),(4,1)) if (width,height)==(5,3) else ((0,0),(width-1,height-1))
    def inside(self, u):
        return 0 <= u[0] < self.width and 0 <= u[1] < self.height
    def name(self,u):
        return DEMO_NAMES[u] if (self.width,self.height)==(5,3) else f"({u[0]},{u[1]})"
    def order(self,u):
        return self.name(u) if (self.width,self.height)==(5,3) else u
    def neighbors(self,u):
        x,y=u
        return sorted((v for v in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if self.inside(v)),key=self.order)
    get_neighbors = neighbors
    def cost(self,u,v):
        return 1 if self.inside(u) and self.inside(v) and u not in self.blocked and v not in self.blocked and abs(u[0]-v[0])+abs(u[1]-v[1])==1 else inf
    def set_blocked(self,u,blocked=True):
        if not self.inside(u): raise ValueError("Outside grid")
        if blocked: self.blocked.add(u)
        else: self.blocked.discard(u)
    def copy(self):
        return GridMap(self.width,self.height,self.blocked)

def bfs_distance(grid,start,goal):
    """Independent shortest-path oracle for unit-cost edges (tests/experiments)."""
    if start in grid.blocked or goal in grid.blocked: return inf
    q=deque([(start,0)])
    seen={start}
    while q:
        u,d=q.popleft()
        if u==goal: return d
        for v in grid.neighbors(u):
            if v not in seen and grid.cost(u,v)==1:
                seen.add(v); q.append((v,d+1))
    return inf
