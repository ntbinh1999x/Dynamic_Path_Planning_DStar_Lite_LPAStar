"""Matched-pair Wilcoxon tests, descriptive statistics and reproducible plots."""
from pathlib import Path
import warnings
import pandas as pd
from scipy.stats import wilcoxon
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def analyze(rows,out):
    out=Path(out); df=pd.DataFrame(rows); df.to_csv(out/"benchmark.csv",index=False,encoding="utf-8-sig")
    factors=["mode","size","density","events"]
    measures=["initial_ms","total_planning_ms","mean_replan_ms","pops","replan_pops","path_cost"]
    group=df.groupby(factors+["algorithm"])
    summary=group.agg(runs=("success","size"),success_rate=("success","mean"),median_total_ms=("total_planning_ms","median"),
                      median_replan_ms=("mean_replan_ms","median"),median_pops=("pops","median"),median_path_cost=("path_cost","median")).reset_index()
    summary.to_csv(out/"summary.csv",index=False,encoding="utf-8-sig")
    tests=[]
    for key,subset in df.groupby(factors):
        for metric in measures:
            wide=subset.pivot(index="seed",columns="algorithm",values=metric).reindex(columns=["D* Lite","LPA*"]).dropna()
            x=wide["D* Lite"].astype(float); y=wide["LPA*"].astype(float); diff=(x-y).round(12)
            n=len(diff); nz=int((diff!=0).sum()); stat=p=None
            if n==0:status="no_complete_pairs"
            elif nz==0: status="all_differences_zero"
            else:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    result=wilcoxon(diff,alternative="two-sided",zero_method="wilcox",method="auto")
                stat,p=float(result.statistic),float(result.pvalue)
                status="exploratory_small_n" if n<10 or nz<10 else "ok"
            tests.append(dict(zip(factors,key))|dict(metric=metric,n_pairs=n,n_nonzero=nz,excluded_pairs=subset["seed"].nunique()-n,
                     median_dstar=float(x.median()) if n else None,median_lpa=float(y.median()) if n else None,
                     median_paired_difference=float(diff.median()) if n else None,W=stat,p_value=p,status=status))
    pd.DataFrame(tests).to_csv(out/"wilcoxon.csv",index=False,encoding="utf-8-sig")
    for mode,sub in df.groupby("mode"):
        fig,axes=plt.subplots(1,3,figsize=(13,4.2))
        for ax,metric,title in zip(axes,["total_planning_ms","pops","success"],["Median planning time (ms)","Median queue pops","Success rate (%)"]):
            vals=sub.groupby(["size","algorithm"])[metric].agg("mean" if metric=="success" else "median").unstack()
            if metric=="success":vals*=100
            vals.plot.bar(ax=ax,color=["#176b8b","#e38a39"],rot=0)
            ax.set_title(title); ax.set_xlabel("Grid side"); ax.grid(axis="y",alpha=.2); ax.legend(fontsize=8)
            if metric=="success":ax.set_ylim(0,105)
        fig.suptitle(f"{mode.title()} protocol · aggregated over densities/events/seeds",fontweight="bold")
        fig.tight_layout(); fig.savefig(out/f"comparison_{mode}.png",dpi=160); plt.close(fig)
