"""Lexicographic key queue, lazy deletion, deterministic equal-key order."""
import heapq
from itertools import count
from math import inf
INF_KEY=(inf,inf)

class PriorityQueue:
    def __init__(self,order=lambda u:u):
        self.heap=[]; self.active={}; self.seq=count(); self.order=order
    def put(self,u,key):
        entry=(key,self.order(u),next(self.seq),u)
        self.active[u]=entry
        heapq.heappush(self.heap,entry)
        if len(self.heap)>3*len(self.active)+100:
            self.heap=list(self.active.values()); heapq.heapify(self.heap)
    def remove(self,u):
        self.active.pop(u,None)
    def _clean(self):
        while self.heap and self.active.get(self.heap[0][3])!=self.heap[0]:
            heapq.heappop(self.heap)
    def top_key(self):
        self._clean()
        return self.heap[0][0] if self.heap else INF_KEY
    def pop(self):
        self._clean()
        if not self.heap: raise IndexError("Empty queue")
        key,_,_,u=heapq.heappop(self.heap); del self.active[u]
        return u,key
    def entries(self):
        return [(e[3],e[0]) for e in sorted(self.active.values())]
    def __len__(self): return len(self.active)
    def __contains__(self,u): return u in self.active
