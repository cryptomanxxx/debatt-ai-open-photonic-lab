# OPA-M-001 — request cadence and optical idle overhead (2026-12-26)

Analytical reanalysis of archived numerical evidence, not physical measurement, fabrication, DRC or DARE qualification.

## Predeclared plan
```text
OPA-M-001 idle duty-cycle sensitivity, frozen main e1875ae9072b8f7ceb28da4c33b2fd2e0dcab4a2. Exact original result.json blob c313bf5ccb6cffaed3c82c0cec4b051d2a322cd8, SHA256 d1a70d53277d5e7885c78795ee17edf257020d4f2f82be5547e3a9e50e9daf61. Extend 22 Dec active-power analysis to equal request cadence. Hypothesis: added optical idle load can erase active energy savings at sufficiently sparse arrivals. Both paths idle at hypothetical 5 W after completion; optical idle-only extra load 0,1,5 W. Common period L=max(active durations)*f, f=1,2,10,100. Compare cycle energy and optical extra-idle break-even. Exclude blocked/zero-transfer. Validate independent identities including identical common idle energy when durations equal and break-even closure; no physical fit, no re-execution of historical workflows. One CPU, 1800s, <=1MiB output file, no live data/model/GPU.
```
Plan SHA256 6c5d572f1316217e3937955b283c5663d379a3ef81f426726a8a3cb648009323. Source exact checksum and blob match [archive provenance](../results/opa-m-001/provenance.json), workflow 45399961474, artifact 14923590333, PR #257. The prior [active fixed-power report](OPA-M-001-POWER-HEADROOM-20261222.md) assumes overhead during the active answer only. This study adds idle intervals under identical request cadence, preserving the original active path results and using new explicitly hypothetical idle power.

## Method and reproduction
For common period L=max(D_e,D_o)*f, active duration D, active energy E, cycle electronic energy E_e+5*(L-D_e), optical E_o+(5+W)*(L-D_o). W is incremental optical-only idle watts; not power during the answer. Break-even W=(E_e+5*(L-D_e)-E_o-5*(L-D_o))/(L-D_o) when optical idle time is positive, NA otherwise. Negative headroom means already worse at W=0. Arrival period fixed across paths, no batch or queuing. Save as idle.py, SHA256 e547fc2ffa631be4aba0d133417e20135ced9b941e5281e8e3feadf8460097b3; copy exact archived result to source.json.
```python
import os,sys,resource,hashlib,json,math
from pathlib import Path
assert len(os.sched_getaffinity(0))==1
resource.setrlimit(resource.RLIMIT_FSIZE,(1048576,1048576))
def deny(e,a):
    if e.startswith(('socket.','subprocess.','ctypes.')) or e in ('os.system','os.exec','os.spawn'):
        raise RuntimeError(e)
sys.addaudithook(deny)
raw=Path("source.json").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="d1a70d53277d5e7885c78795ee17edf257020d4f2f82be5547e3a9e50e9daf61"
assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()=="c313bf5ccb6cffaed3c82c0cec4b051d2a322cd8"
doc=json.loads(raw); assert doc["physical_measurement"] is False
def close(a,b):
    assert math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-8)
print("scenario,profile,f,break_even_extra_idle_W,ratio_0W,ratio_1W,ratio_5W")
for row in doc["scenarios"]:
    e=row["electronic"]["metrics"]
    for k in ("matchedWdm","widerWdm"):
        opt=row[k]; m=opt["metrics"]
        if e is None or m is None or row["linkGBPerToken"]==0 or opt["blocked"]:
            print(f"{row['id']},{k},excluded"); continue
        ee=sum(e["energy"].values()); eo=sum(m["energy"].values())
        de=e["answerSeconds"]; do=m["answerSeconds"]
        close(ee,e["totalJ"]); close(eo,m["totalJ"])
        for f in (1,2,10,100):
            L=max(de,do)*f; ie=L-de; io=L-do
            a=ee+5*ie; b=eo+5*io
            close(a-b,ee-eo+5*(do-de))
            margin=(a-b)/io if io>0 else None
            if margin is not None: close(b+margin*io,a)
            vals=[(b+w*io)/a for w in (0,1,5)]
            assert vals==sorted(vals)
            print(f"{row['id']},{k},{f},{'NA' if margin is None else format(margin,'.6f')},"+",".join(f"{r:.6f}" for r in vals))
```
Python 3.12.16 on 2026-12-26, `time timeout 1800 taskset -c 0 python -I -B idle.py > results.csv`. 0.036 s wall, 0.022 s user, 0.013 s sys, 5,092 B output; single CPU affinity asserted; 1 MiB per-file limit and audit hook deny socket/process operations (not OS network isolation); no new external data, GPU or paid compute. All 72 eligible scenario/cadence comparisons passed component-sum and break-even identity checks; four optical-path pairs excluded as blocked/resident per archive. CSV SHA256 187f2111bcf4a6cba77316b876385f0bdedf3cce6ff7cf2a794e705c5d98faeb.
```csv
scenario,profile,f,break_even_extra_idle_W,ratio_0W,ratio_1W,ratio_5W
dense-link-limited,matchedWdm,1,NA,0.998881,0.998881,0.998881
dense-link-limited,matchedWdm,2,0.042914,0.999010,1.022076,1.114339
dense-link-limited,matchedWdm,10,0.004768,0.999485,1.107458,1.539349
dense-link-limited,matchedWdm,100,0.000433,0.999920,1.185537,1.928008
dense-link-limited,widerWdm,1,30.952426,0.339404,0.360747,0.446116
dense-link-limited,widerWdm,2,13.932213,0.415590,0.457537,0.625323
dense-link-limited,widerWdm,10,2.580487,0.696036,0.813829,1.285002
dense-link-limited,widerWdm,100,0.253827,0.952496,1.139648,1.888258
dense-ingress-limited,matchedWdm,1,NA,1.005084,1.005084,1.005084
dense-ingress-limited,matchedWdm,2,-0.190754,1.004486,1.028003,1.122069
dense-ingress-limited,matchedWdm,10,-0.021195,1.002312,1.111372,1.547614
dense-ingress-limited,matchedWdm,100,-0.001927,1.000358,1.186266,1.929895
dense-ingress-limited,widerWdm,1,NA,1.005084,1.005084,1.005084
dense-ingress-limited,widerWdm,2,-0.190754,1.004486,1.028003,1.122069
dense-ingress-limited,widerWdm,10,-0.021195,1.002312,1.111372,1.547614
dense-ingress-limited,widerWdm,100,-0.001927,1.000358,1.186266,1.929895
dense-controller-limited,matchedWdm,1,NA,1.008917,1.008917,1.008917
dense-controller-limited,matchedWdm,2,-0.330172,1.007856,1.031650,1.126827
dense-controller-limited,matchedWdm,10,-0.036686,1.004025,1.113745,1.552624
dense-controller-limited,matchedWdm,100,-0.003335,1.000621,1.186701,1.931024
dense-controller-limited,widerWdm,1,NA,1.008917,1.008917,1.008917
dense-controller-limited,widerWdm,2,-0.330172,1.007856,1.031650,1.126827
dense-controller-limited,widerWdm,10,-0.036686,1.004025,1.113745,1.552624
dense-controller-limited,widerWdm,100,-0.003335,1.000621,1.186701,1.931024
dense-host-ram-limited,matchedWdm,1,NA,1.008917,1.008917,1.008917
dense-host-ram-limited,matchedWdm,2,-0.330172,1.007856,1.031650,1.126827
dense-host-ram-limited,matchedWdm,10,-0.036686,1.004025,1.113745,1.552624
dense-host-ram-limited,matchedWdm,100,-0.003335,1.000621,1.186701,1.931024
dense-host-ram-limited,widerWdm,1,NA,1.008917,1.008917,1.008917
dense-host-ram-limited,widerWdm,2,-0.330172,1.007856,1.031650,1.126827
dense-host-ram-limited,widerWdm,10,-0.036686,1.004025,1.113745,1.552624
dense-host-ram-limited,widerWdm,100,-0.003335,1.000621,1.186701,1.931024
dense-ssd-limited,matchedWdm,1,NA,1.011995,1.011995,1.011995
dense-ssd-limited,matchedWdm,2,-0.474131,1.010648,1.033106,1.122939
dense-ssd-limited,matchedWdm,10,-0.052681,1.005609,1.112084,1.537982
dense-ssd-limited,matchedWdm,100,-0.004789,1.000887,1.186097,1.926939
dense-ssd-limited,widerWdm,1,NA,1.011995,1.011995,1.011995
dense-ssd-limited,widerWdm,2,-0.474131,1.010648,1.033106,1.122939
dense-ssd-limited,widerWdm,10,-0.052681,1.005609,1.112084,1.537982
dense-ssd-limited,widerWdm,100,-0.004789,1.000887,1.186097,1.926939
dense-vram-resident,matchedWdm,excluded
dense-vram-resident,widerWdm,excluded
dense-long-context,matchedWdm,1,NA,1.013836,1.013836,1.013836
dense-long-context,matchedWdm,2,-0.503866,1.012166,1.036310,1.132890
dense-long-context,matchedWdm,10,-0.055985,1.006189,1.116731,1.558900
dense-long-context,matchedWdm,100,-0.005090,1.000948,1.187243,1.932420
dense-long-context,widerWdm,1,29.434826,0.722039,0.731482,0.769255
dense-long-context,widerWdm,2,7.532196,0.755595,0.788043,0.917835
dense-long-context,widerWdm,10,1.083325,0.875671,0.990437,1.449502
dense-long-context,widerWdm,100,0.101893,0.980952,1.167893,1.915660
moe-tiered,matchedWdm,1,NA,0.998893,0.998893,0.998893
moe-tiered,matchedWdm,2,0.045636,0.999013,1.020641,1.107151
moe-tiered,matchedWdm,10,0.005071,0.999471,1.103834,1.521287
moe-tiered,matchedWdm,100,0.000461,0.999915,1.184535,1.923014
moe-tiered,widerWdm,1,32.586470,0.978616,0.979272,0.981897
moe-tiered,widerWdm,2,0.858583,0.980928,1.003141,1.091992
moe-tiered,widerWdm,10,0.097686,0.989775,1.094451,1.513159
moe-tiered,widerWdm,100,0.008905,0.998356,1.183026,1.921707
moe-dense-control,matchedWdm,1,NA,0.999274,0.999274,0.999274
moe-dense-control,matchedWdm,2,0.030001,0.999353,1.020934,1.107258
moe-dense-control,matchedWdm,10,0.003333,0.999653,1.103895,1.520867
moe-dense-control,matchedWdm,100,0.000303,0.999944,1.184530,1.922871
moe-dense-control,widerWdm,1,NA,0.999274,0.999274,0.999274
moe-dense-control,widerWdm,2,0.030001,0.999353,1.020934,1.107258
moe-dense-control,widerWdm,10,0.003333,0.999653,1.103895,1.520867
moe-dense-control,widerWdm,100,0.000303,0.999944,1.184530,1.922871
moe-with-overfetch,matchedWdm,1,NA,0.998529,0.998529,0.998529
moe-with-overfetch,matchedWdm,2,0.060386,0.998689,1.020399,1.107237
moe-with-overfetch,matchedWdm,10,0.006710,0.999298,1.103873,1.522173
moe-with-overfetch,matchedWdm,100,0.000610,0.999887,1.184567,1.923287
moe-with-overfetch,widerWdm,1,34.052474,0.984115,0.984581,0.986447
moe-with-overfetch,widerWdm,2,0.640023,0.985839,1.007965,1.096466
moe-with-overfetch,widerWdm,10,0.072322,0.992421,1.097218,1.516408
moe-with-overfetch,widerWdm,100,0.006587,0.998783,1.183499,1.922361
dense-optical-power-failure,matchedWdm,excluded
dense-optical-power-failure,widerWdm,excluded
```

For dense link-limited wider WDM, optical cycle energy ratio is 0.3394 at f=1 and zero extra idle W, versus 0.9525 at f=100. At 1 W extra idle, the latter becomes 1.1396: no modeled advantage. The wider MoE tiered case crosses from 0.9809 to 1.0031 at f=2 and +1 W. Even the link-limited wider configuration has headroom only 0.254 W at f=100; matched-rate dense has 0.000433 W under the same cadence factor. The magnitude depends strongly on hypothetical idle draw, actual arrival cadence, wake latency, batching, sleep policy, workload shape and existing model assumptions. No measured power, hardware availability, throughput guarantee or material fit claimed. Next: obtain authorized, provenance-preserved measured idle and active power when possible; no live experiments proposed.

## CI cost preflight (2026-12-26)
Public repo; compare approved #356 to frozen main shows only the prior research Markdown added, no workflow or validator changes since previous dated preflight (98 distinct workflow files reviewed). Live research-docs.yml and research-plan.yml standard ubuntu-24.04, local Python validators/test steps only; main push archive-scientific-experiment.yml discovery only, no eligible Experiments run or registry change for this Markdown. No artifact/cache upload, paid provider or fallback for this change. Standard public runner compute is free per https://docs.github.com/en/actions/concepts/billing-and-usage . #350 ancestry and reviewed approval confirmed; no historical push CI claimed. No protected files, DARE gates, workflow, archive or permissions changed. Independent review and post-merge CI required.
