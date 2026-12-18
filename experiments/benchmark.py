"""Benchmark two genuinely separate algorithms; use BFS only as an untimed oracle."""
from time import perf_counter_ns
from math import inf
from collections import defaultdict
from algorithms.dstar_lite import DStarLite
from algorithms.lpa_star import LPAStar
from core.grid import GridMap,bfs_distance

CLASSES={"D* Lite":DStarLite,"LPA*":LPAStar}

def validate(a,path):
    expected=bfs_distance(a.grid,a.start,a.goal)
    actual=len(path)-1 if path else inf
    if expected!=actual or a.distance()!=expected:
        raise AssertionError(f"Oracle mismatch: {a.__class__.__name__}: {expected=} {actual=} g={a.distance()}")
    if path and (path[0]!=a.start or path[-1]!=a.goal or any(a.grid.cost(u,v)!=1 for u,v in zip(path,path[1:]))):
        raise AssertionError("Invalid path")

def measure(sc,algorithm,mode):
    cls=CLASSES[algorithm]; known=GridMap(sc.n,sc.n,sc.blocked)
    pos=known.start; goal=known.goal
    t=perf_counter_ns(); a=cls(known); a.compute_shortest_path(); path=a.path()
    init_ms=(perf_counter_ns()-t)/1e6
    validate(a,path)
    initial_cost=len(path)-1 if path else None
    sums=defaultdict(int)
    def collect():
        for k in ("pops","expanded","rekeys","updates"):sums[k]+=getattr(a,k)
    replan_ms=[]; replan_pops=[]; resets=0; observed=0; applied=0; skipped=0; moves=0
    def replan(changes):
        nonlocal a,path,resets,observed
        observed+=len(changes); before=a.pops
        t=perf_counter_ns()
        if algorithm=="LPA*" and mode=="moving" and a.start!=pos:
            # Original LPA* holds its root fixed. Restart only when repair needs new root.
            collect()
            for u,b in changes.items():known.set_blocked(u,b)
            a=cls(known,start=pos,goal=goal); resets+=1; before=0
        else:a.change_cells(changes)
        a.compute_shortest_path(); path=a.path()
        replan_ms.append((perf_counter_ns()-t)/1e6)
        replan_pops.append(a.pops-before)
        validate(a,path)
    if mode=="fixed":
        for _,u in sc.changes:
            applied+=1; replan({u:u not in known.blocked})
        success=bool(path); final_cost=len(path)-1 if path else None; outcome="path" if success else "no_path"
    elif mode=="moving":
        truth=known.copy(); schedule=dict(sc.changes)
        max_tick=max(schedule,default=0)+4*sc.n*sc.n
        for tick in range(1,max_tick+1):
            if pos==goal:break
            if tick in schedule:
                u=schedule[tick]
                if u==pos:skipped+=1
                else:truth.set_blocked(u,u not in truth.blocked);applied+=1
            # Sensor only observes incident cells. Initial map is known.
            visible={pos,*truth.neighbors(pos)}
            changes={u:u in truth.blocked for u in visible if (u in truth.blocked)!=(u in known.blocked)}
            if changes:replan(changes)
            if not path or len(path)<2:
                if tick>=max(schedule,default=0):break
                continue
            # The cached path begins at current position even for fixed-root LPA*.
            nxt=path[1]
            if truth.cost(pos,nxt)!=1:raise AssertionError("Robot would hit obstacle")
            if algorithm=="D* Lite":a.move_start(nxt)
            pos=nxt; path=path[1:]; moves+=1
        success=pos==goal; final_cost=moves if success else None
        outcome="goal" if success else "no_path_or_tick_limit"
    else:raise ValueError(mode)
    collect()
    return dict(scenario=sc.id,mode=mode,algorithm=algorithm,size=sc.n,density=sc.density,events=sc.events,seed=sc.seed,
        success=int(success),outcome=outcome,initial_cost=initial_cost,path_cost=final_cost,moves=moves,
        changes_applied=applied,changes_skipped=skipped,changes_observed=observed,replans=len(replan_ms),lpa_resets=resets,
        initial_ms=init_ms,total_replan_ms=sum(replan_ms),mean_replan_ms=sum(replan_ms)/len(replan_ms) if replan_ms else None,
        total_planning_ms=init_ms+sum(replan_ms),replan_pops=sum(replan_pops),**sums)
