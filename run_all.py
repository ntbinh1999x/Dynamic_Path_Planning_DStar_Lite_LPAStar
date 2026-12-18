"""Generate inputs, run paired experiments, save raw CSV, statistics and charts."""
import argparse,csv,json,platform,sys
from datetime import datetime
from pathlib import Path
from itertools import product
from experiments.generate_data import generate
from experiments.benchmark import measure
from experiments.statistics import analyze

def main():
    parser=argparse.ArgumentParser()
    level=parser.add_mutually_exclusive_group()
    level.add_argument("--quick",action="store_true",help="Small smoke-test experiment (default)")
    level.add_argument("--full",action="store_true",help="810 paired scenarios per mode")
    parser.add_argument("--mode",choices=["fixed","moving","both"],default="both")
    parser.add_argument("--seeds",type=int,help="Override seed count")
    parser.add_argument("--output",type=Path,help="Output folder; must be new")
    args=parser.parse_args()
    sizes,densities,events,ns=([20,50,100],[.1,.2,.3],[5,10,20],30) if args.full else ([20],[.1,.3],[5],3)
    if args.seeds is not None:
        if args.seeds<1:parser.error("--seeds must be positive")
        ns=args.seeds
    modes=["fixed","moving"] if args.mode=="both" else [args.mode]
    out=args.output or Path("results")/datetime.now().strftime("%Y%m%d_%H%M%S")
    out.mkdir(parents=True,exist_ok=False)
    import numpy,scipy,pandas,matplotlib
    meta=dict(python=sys.version,platform=platform.platform(),processor=platform.processor(),numpy=numpy.__version__,scipy=scipy.__version__,
              pandas=pandas.__version__,matplotlib=matplotlib.__version__,sizes=sizes,densities=densities,events=events,seeds=list(range(ns)),modes=modes,
              protocol="fixed: shared changes known instantly, endpoints fixed; moving: shared tick schedule, initial map known, sensor radius 1, LPA* reinitializes only if moved when replanning",
              timing="perf_counter_ns: initialization/change updates + compute + path extraction; excludes input generation, validation, motion and GUI",
              status="running")
    (out/"config.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    rows=[]; combos=list(product(sizes,densities,events,range(ns)))
    with (out/"scenarios.jsonl").open("w",encoding="utf-8") as sf, (out/"raw_progress.csv").open("w",newline="",encoding="utf-8-sig") as rf:
        writer=None
        for idx,combo in enumerate(combos):
            sc=generate(*combo); sf.write(json.dumps(sc.__dict__)+"\n"); sf.flush()
            for mode in modes:
                algs=["D* Lite","LPA*"] if idx%2==0 else ["LPA*","D* Lite"]
                for algorithm in algs:
                    row=measure(sc,algorithm,mode); rows.append(row)
                    if writer is None:writer=csv.DictWriter(rf,fieldnames=list(row));writer.writeheader()
                    writer.writerow(row);rf.flush()
            print(f"{idx+1}/{len(combos)} | {sc.id}",flush=True)
    analyze(rows,out)
    meta["status"]="complete";meta["runs"]=len(rows);(out/"config.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    print(f"Complete: {len(rows)} runs. Results: {out.resolve()}")

if __name__=="__main__":main()
