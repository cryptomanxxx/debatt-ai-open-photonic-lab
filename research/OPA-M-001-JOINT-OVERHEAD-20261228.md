# OPA-M-001: joint optical startup and idle overhead

## Predeclared plan
```text
OPA-M-001 joint burst startup and idle-energy sensitivity, frozen 7f98810bdfc991aa4bbfa1931eb3826d0b50c4c5. Source results/opa-m-001/result.json Git blob c313bf5ccb6cffaed3c82c0cec4b051d2a322cd8 SHA256 d1a70d53277d5e7885c78795ee17edf257020d4f2f82be5547e3a9e50e9daf61. Hypothesis: both fixed burst startup and idle-only power jointly shrink break-even region. Independent serial requests n=1,4,8 with period n*max(de,do)*f, f=1,10,100; idle 5 W both, optical extra idle 0,1,5 W; startup 10 J once per burst, no startup delay; no waiting overlap. Compare total energies and break-even extra idle power if positive idle interval, require n*do<=8*de for optical completion. Check direct total vs analytical margin, closure and f monotonicity at fixed n. Exclude blocked/zero-transfer. One CPU 1800s, 1MiB output file.
```

## Reproduction
Save as joint.py.
```python
import os,sys,resource,hashlib,json,math
from pathlib import Path
assert len(os.sched_getaffinity(0))==1
resource.setrlimit(resource.RLIMIT_FSIZE,(1048576,1048576))
def deny(e,a):
    if e.startswith(('socket.','subprocess.','ctypes.')) or e in ('os.system','os.exec','os.spawn'): raise RuntimeError(e)
sys.addaudithook(deny)
raw=Path('source.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='d1a70d53277d5e7885c78795ee17edf257020d4f2f82be5547e3a9e50e9daf61'
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()=='c313bf5ccb6cffaed3c82c0cec4b051d2a322cd8'
doc=json.loads(raw);assert doc['physical_measurement'] is False
print('scenario,profile,batch,period_factor,extra_idle_break_even_W,win_0W,win_1W,win_5W')
checks=0
for row in doc['scenarios']:
    e=row['electronic']['metrics']
    for key in ('matchedWdm','widerWdm'):
        opt=row[key];m=opt['metrics']
        if e is None or m is None or row['linkGBPerToken']==0 or opt['blocked']:continue
        de=e['answerSeconds'];do=m['answerSeconds'];ee=e['totalJ'];eo=m['totalJ']
        assert min(de,do)>0 and all(math.isclose(sum(v['energy'].values()),v['totalJ'],rel_tol=1e-8) for v in (e,m))
        for n in (1,4,8):
            if n*do>8*de:continue
            prev=None
            for f in (1,10,100):
                L=n*max(de,do)*f;ie=L-n*de;io=L-n*do
                A=n*ee+5*ie;B=n*eo+5*io+10
                margin=n*(ee-eo+5*(do-de))-10
                assert math.isclose(A-B,margin,rel_tol=1e-8,abs_tol=1e-8)
                wins=[]
                for w in (0,1,5):
                    direct=A-(B+w*io);analytic=margin-w*io
                    assert math.isclose(direct,analytic,rel_tol=1e-8,abs_tol=1e-8)
                    wins.append(int(direct>1e-8));checks+=1
                if prev is not None:assert all(a>=b for a,b in zip(prev,wins))
                prev=wins
                cap=margin/io if io>0 else None
                if cap is not None:assert math.isclose(B+cap*io,A,rel_tol=1e-8,abs_tol=1e-8)
                print(row['id'],key,n,f,'NA' if cap is None else round(cap,6),*wins,sep=',')
print('checks',checks)
```
Actual command: `time timeout 1800 taskset -c 0 python -I -B joint.py > results.csv`, Python 3.12.16. Wall 0.049s, 5855 bytes, 360 energy-comparison checks plus closure and monotonicity. One CPU affinity asserted, 1MiB output file limit and audit hook deny socket/process operations (not OS network isolation); no new external experiment, GPU or paid resources.

```text
scenario,profile,batch,period_factor,extra_idle_break_even_W,win_0W,win_1W,win_5W
dense-link-limited,matchedWdm,1,1,NA,0,0,0
dense-link-limited,matchedWdm,1,10,-0.00814,0,0,0
dense-link-limited,matchedWdm,1,100,-0.00074,0,0,0
dense-link-limited,matchedWdm,4,1,NA,1,1,1
dense-link-limited,matchedWdm,4,10,0.001541,1,0,0
dense-link-limited,matchedWdm,4,100,0.00014,1,0,0
dense-link-limited,widerWdm,1,1,30.810508,1,1,1
dense-link-limited,widerWdm,1,10,2.568655,1,1,0
dense-link-limited,widerWdm,1,100,0.252664,1,0,0
dense-link-limited,widerWdm,4,1,30.916947,1,1,1
dense-link-limited,widerWdm,4,10,2.577529,1,1,0
dense-link-limited,widerWdm,4,100,0.253536,1,0,0
dense-link-limited,widerWdm,8,1,30.934687,1,1,1
dense-link-limited,widerWdm,8,10,2.579008,1,1,0
dense-link-limited,widerWdm,8,100,0.253682,1,0,0
dense-ingress-limited,matchedWdm,1,1,NA,0,0,0
dense-ingress-limited,matchedWdm,1,10,-0.030904,0,0,0
dense-ingress-limited,matchedWdm,1,100,-0.002809,0,0,0
dense-ingress-limited,matchedWdm,4,1,NA,0,0,0
dense-ingress-limited,matchedWdm,4,10,-0.023622,0,0,0
dense-ingress-limited,matchedWdm,4,100,-0.002147,0,0,0
dense-ingress-limited,widerWdm,1,1,NA,0,0,0
dense-ingress-limited,widerWdm,1,10,-0.030904,0,0,0
dense-ingress-limited,widerWdm,1,100,-0.002809,0,0,0
dense-ingress-limited,widerWdm,4,1,NA,0,0,0
dense-ingress-limited,widerWdm,4,10,-0.023622,0,0,0
dense-ingress-limited,widerWdm,4,100,-0.002147,0,0,0
dense-controller-limited,matchedWdm,1,1,NA,0,0,0
dense-controller-limited,matchedWdm,1,10,-0.044486,0,0,0
dense-controller-limited,matchedWdm,1,100,-0.004044,0,0,0
dense-controller-limited,matchedWdm,4,1,NA,0,0,0
dense-controller-limited,matchedWdm,4,10,-0.038636,0,0,0
dense-controller-limited,matchedWdm,4,100,-0.003512,0,0,0
dense-controller-limited,widerWdm,1,1,NA,0,0,0
dense-controller-limited,widerWdm,1,10,-0.044486,0,0,0
dense-controller-limited,widerWdm,1,100,-0.004044,0,0,0
dense-controller-limited,widerWdm,4,1,NA,0,0,0
dense-controller-limited,widerWdm,4,10,-0.038636,0,0,0
dense-controller-limited,widerWdm,4,100,-0.003512,0,0,0
dense-host-ram-limited,matchedWdm,1,1,NA,0,0,0
dense-host-ram-limited,matchedWdm,1,10,-0.044486,0,0,0
dense-host-ram-limited,matchedWdm,1,100,-0.004044,0,0,0
dense-host-ram-limited,matchedWdm,4,1,NA,0,0,0
dense-host-ram-limited,matchedWdm,4,10,-0.038636,0,0,0
dense-host-ram-limited,matchedWdm,4,100,-0.003512,0,0,0
dense-host-ram-limited,widerWdm,1,1,NA,0,0,0
dense-host-ram-limited,widerWdm,1,10,-0.044486,0,0,0
dense-host-ram-limited,widerWdm,1,100,-0.004044,0,0,0
dense-host-ram-limited,widerWdm,4,1,NA,0,0,0
dense-host-ram-limited,widerWdm,4,10,-0.038636,0,0,0
dense-host-ram-limited,widerWdm,4,100,-0.003512,0,0,0
dense-ssd-limited,matchedWdm,1,1,NA,0,0,0
dense-ssd-limited,matchedWdm,1,10,-0.053017,0,0,0
dense-ssd-limited,matchedWdm,1,100,-0.00482,0,0,0
dense-ssd-limited,matchedWdm,4,1,NA,0,0,0
dense-ssd-limited,matchedWdm,4,10,-0.052765,0,0,0
dense-ssd-limited,matchedWdm,4,100,-0.004797,0,0,0
dense-ssd-limited,widerWdm,1,1,NA,0,0,0
dense-ssd-limited,widerWdm,1,10,-0.053017,0,0,0
dense-ssd-limited,widerWdm,1,100,-0.00482,0,0,0
dense-ssd-limited,widerWdm,4,1,NA,0,0,0
dense-ssd-limited,widerWdm,4,10,-0.052765,0,0,0
dense-ssd-limited,widerWdm,4,100,-0.004797,0,0,0
dense-long-context,matchedWdm,1,1,NA,0,0,0
dense-long-context,matchedWdm,1,10,-0.061408,0,0,0
dense-long-context,matchedWdm,1,100,-0.005583,0,0,0
dense-long-context,matchedWdm,4,1,NA,0,0,0
dense-long-context,matchedWdm,4,10,-0.057341,0,0,0
dense-long-context,matchedWdm,4,100,-0.005213,0,0,0
dense-long-context,widerWdm,1,1,29.292908,1,1,1
dense-long-context,widerWdm,1,10,1.078102,1,1,0
dense-long-context,widerWdm,1,100,0.101402,1,0,0
dense-long-context,widerWdm,4,1,29.399346,1,1,1
dense-long-context,widerWdm,4,10,1.082019,1,1,0
dense-long-context,widerWdm,4,100,0.10177,1,0,0
dense-long-context,widerWdm,8,1,29.417086,1,1,1
dense-long-context,widerWdm,8,10,1.082672,1,1,0
dense-long-context,widerWdm,8,100,0.101832,1,0,0
moe-tiered,matchedWdm,1,1,NA,0,0,0
moe-tiered,matchedWdm,1,10,-0.029066,0,0,0
moe-tiered,matchedWdm,1,100,-0.002642,0,0,0
moe-tiered,matchedWdm,4,1,NA,0,0,0
moe-tiered,matchedWdm,4,10,-0.003463,0,0,0
moe-tiered,matchedWdm,4,100,-0.000315,0,0,0
moe-tiered,widerWdm,1,1,21.233287,1,1,1
moe-tiered,widerWdm,1,10,0.063652,1,0,0
moe-tiered,widerWdm,1,100,0.005802,1,0,0
moe-tiered,widerWdm,4,1,29.748174,1,1,1
moe-tiered,widerWdm,4,10,0.089177,1,0,0
moe-tiered,widerWdm,4,100,0.008129,1,0,0
moe-tiered,widerWdm,8,1,31.167322,1,1,1
moe-tiered,widerWdm,8,10,0.093432,1,0,0
moe-tiered,widerWdm,8,100,0.008517,1,0,0
moe-dense-control,matchedWdm,1,1,NA,0,0,0
moe-dense-control,matchedWdm,1,10,-0.000649,0,0,0
moe-dense-control,matchedWdm,1,100,-5.9e-05,0,0,0
moe-dense-control,matchedWdm,4,1,NA,1,1,1
moe-dense-control,matchedWdm,4,10,0.002338,1,0,0
moe-dense-control,matchedWdm,4,100,0.000213,1,0,0
moe-dense-control,widerWdm,1,1,NA,0,0,0
moe-dense-control,widerWdm,1,10,-0.000649,0,0,0
moe-dense-control,widerWdm,1,100,-5.9e-05,0,0,0
moe-dense-control,widerWdm,4,1,NA,1,1,1
moe-dense-control,widerWdm,4,10,0.002338,1,0,0
moe-dense-control,widerWdm,4,100,0.000213,1,0,0
moe-with-overfetch,matchedWdm,1,1,NA,0,0,0
moe-with-overfetch,matchedWdm,1,10,-0.007125,0,0,0
moe-with-overfetch,matchedWdm,1,100,-0.000648,0,0,0
moe-with-overfetch,matchedWdm,4,1,NA,1,1,1
moe-with-overfetch,matchedWdm,4,10,0.003251,1,0,0
moe-with-overfetch,matchedWdm,4,100,0.000296,1,0,0
moe-with-overfetch,widerWdm,1,1,27.552436,1,1,1
moe-with-overfetch,widerWdm,1,10,0.058517,1,0,0
moe-with-overfetch,widerWdm,1,100,0.00533,1,0,0
moe-with-overfetch,widerWdm,4,1,32.427464,1,1,1
moe-with-overfetch,widerWdm,4,10,0.068871,1,0,0
moe-with-overfetch,widerWdm,4,100,0.006273,1,0,0
moe-with-overfetch,widerWdm,8,1,33.239969,1,1,1
moe-with-overfetch,widerWdm,8,10,0.070596,1,0,0
moe-with-overfetch,widerWdm,8,100,0.00643,1,0,0
checks 360
0b88a98894eeff038753abc1efe5c499c4a1a8672f3836428c59a9faacda819f  p28/plan.txt
aad0c1cc2b4130fafe69517910dd052953ab75b0b6c213510ad510fc4aaed262  p28/joint.py
ee9e9a71e5f5bbbd1cb114912a8832dce5adb7e025bb3718bbe4c154ee3d8ca4  p28/results.csv
```

Save exact frozen results/opa-m-001/result.json as source.json. Numerical sensitivity on archived simulation, not hardware. For matched dense-link-limited at batch four, 10J startup still allows active savings, but at period factor 10 only ~0.001541 W extra idle power breaks even, at factor 100 ~0.000140 W. Wider WDM batch four permits ~2.58 W at factor 10, ~0.254 W at factor 100. At f=1 with no optical idle interval, NA means extra idle power irrelevant; negative margin means no nonnegative extra power can win. The strict-win comparison uses 1e-8 J tolerance; no empirical measurements, no DRC/fabrication, no arrival or startup latency calibration, no legacy DARE requalification. Next: consolidate these three studies before considering editorial manuscript; avoid redundant sensitivity sweeps.

## CI preflight 2026-12-28
Main unchanged since yesterday workflow audit; Research documentation and Research Plan CI standard ubuntu-24.04, no persistent output or paid calls. Main push Archive scientific experiment discovery job is also triggered; no experiment path changed; previous exact main run 52089811902 skipped source staging and branch creation. No external runner. Historical #350 reviewed head badf04eeb2aeab425b8d418320dd98cc66a721ba and ancestor verified, historical push CI absent as path-filtered, #356 green. No DARE state change. Public standard hosted CI compute free per https://docs.github.com/en/actions/concepts/billing-and-usage . No governance change or editorial submission. Independent Codex and Main CI required.
