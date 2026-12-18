"""Incremental search common to LPA* and D* Lite on a symmetric grid."""
from math import inf
from core.heuristic import manhattan
from core.priority_queue import PriorityQueue

class IncrementalSearch:
    backward=False
    def __init__(self,grid,start=None,goal=None,trace=False):
        self.grid=grid
        self.start=grid.start if start is None else start
        self.goal=grid.goal if goal is None else goal
        if self.start in grid.blocked or self.goal in grid.blocked:
            raise ValueError("Endpoints must be free")
        self.last_start=self.start; self.km=0; self.trace=trace
        self.g=dict.fromkeys(grid.nodes,inf); self.rhs=dict.fromkeys(grid.nodes,inf)
        self.U=PriorityQueue(grid.order)
        self.pops=0; self.expanded=0; self.rekeys=0; self.updates=0
        self.last=None
        self.rhs[self.root]=0
        self.U.put(self.root,self.key(self.root))
    @property
    def root(self): return self.goal if self.backward else self.start
    @property
    def target(self): return self.start if self.backward else self.goal
    def h(self,u): return manhattan(self.target,u)
    def key(self,u):
        m=min(self.g[u],self.rhs[u])
        return (m+self.h(u)+(self.km if self.backward else 0),m)
    def pending(self):
        return self.U.top_key()<self.key(self.target) or self.g[self.target]!=self.rhs[self.target]
    def update_vertex(self,u,log=None):
        self.updates+=1
        before=self.rhs[u]
        terms=[(v,self.grid.cost(u,v),self.g[v]) for v in self.grid.neighbors(u)] if u!=self.root else []
        self.rhs[u]=0 if u==self.root else min((c+g for v,c,g in terms),default=inf)
        self.U.remove(u)
        if self.g[u]!=self.rhs[u]: self.U.put(u,self.key(u))
        if log is not None:
            log.append(dict(node=u,g=self.g[u],old_rhs=before,rhs=self.rhs[u],terms=terms,key=self.key(u),h=self.h(u),km=self.km))
    def step(self):
        """Exactly one queue pop, including a stale-key reinsert if required."""
        if not self.pending(): return None
        u,old=self.U.pop()
        new=self.key(u); a,b=self.g[u],self.rhs[u]
        self.pops+=1; log=[] if self.trace else None
        if self.backward and old<new:
            self.U.put(u,new); action="rekey"; self.rekeys+=1
        elif a>b:
            self.g[u]=b; self.expanded+=1; action="lower"
            for v in self.grid.neighbors(u): self.update_vertex(v,log)
        else:
            self.g[u]=inf; self.expanded+=1; action="raise"
            self.update_vertex(u,log)
            for v in self.grid.neighbors(u): self.update_vertex(v,log)
        self.last=dict(node=u,old_key=old,new_key=new,g_before=a,rhs_before=b,g_after=self.g[u],action=action,updates=log or [],h=self.h(u),km=self.km)
        return self.last
    def compute_shortest_path(self):
        start=self.pops
        while self.pending():
            self.step()
        return self.pops-start
    def change_cells(self,changes):
        """Apply all observation changes, then update endpoints of changed edges."""
        changes={u:b for u,b in changes.items() if (u in self.grid.blocked)!=b}
        if not changes: return []
        for u,b in changes.items():
            if not self.grid.inside(u) or (b and u in (self.start,self.goal)):
                raise ValueError("Cannot block active endpoint or out-of-range cell")
        if self.backward:
            self.km+=manhattan(self.last_start,self.start); self.last_start=self.start
        affected=set(changes)
        for u,b in changes.items():
            self.grid.set_blocked(u,b)
            affected.update(self.grid.neighbors(u))
        log=[] if self.trace else None
        for u in sorted(affected,key=self.grid.order): self.update_vertex(u,log)
        self.last=None
        return log or []
    def distance(self):
        return self.g[self.target]
    def path(self,require_ready=True):
        """Optimal path after stopping; choose upper row when ties. Do not use mid-repair."""
        if (require_ready and self.pending()) or self.distance()==inf: return []
        u=self.target; path=[u]; seen={u}
        while u!=self.root:
            candidates=[(self.grid.cost(u,v)+self.g[v],-v[1],v[0],v) for v in self.grid.neighbors(u)]
            if not candidates: return []
            score,_,_,v=min(candidates)
            if score==inf or score!=self.g[u] or v in seen: return []
            path.append(v); seen.add(v); u=v
        return path if self.backward else path[::-1]
