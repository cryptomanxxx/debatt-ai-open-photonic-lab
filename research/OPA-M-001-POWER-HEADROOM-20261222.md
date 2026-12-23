# OPA-M-001 — additional fixed-power headroom (2026-12-22)

**Evidence:** independent numerical reanalysis of an archived analytical model; not measured hardware, DRC, fabrication, DARE requalification or new physical validation.

## Predeclared plan
```text
OPA-M-001 archival energy headroom revalidation, frozen main ae2a5880d09b6c994970f44eca52721ac2059272. Source results/opa-m-001/result.json Git blob c313bf5ccb6cffaed3c82c0cec4b051d2a322cd8, archived SHA256 d1a70d53277d5e7885c78795ee17edf257020d4f2f82be5547e3a9e50e9daf61. Hypothesis: matched-rate substitution offers little fixed-power margin compared with wide-link cases; negative margin possible. Audit all available path pairs: independent sum of energy components, reciprocal token time, energy ratio and speedup; then add hypothetical 0,1,5,10,25 W incremental optical-only fixed overhead throughout answer, compute exact break-even headroom. No recalibration, no new data or hardware. Screens and missing results preserved; exclude zero transferred bits from transport comparison. Standard library, one CPU, 1800 s, <=1 MiB output, zero GPU/paid/external calls.
```
Plan SHA-256 `63526c76528db9e5ed5c519c040fff8a964ee099f26d1f0a719040a5b0e52f6b`. Source bytes match both the Git blob and SHA-256 in [archived provenance](../results/opa-m-001/provenance.json), associated with workflow 45399961474, artifact 14923590333 and original PR #257. The archive's historical provenance is used only for this analytical result, not historical DARE execution evidence.

## Reproduce
From the repository copy `results/opa-m-001/result.json` at frozen revision to source.json. Save exact script as headroom.py (SHA-256 `32c5d50519e8279cfac141ea73eb9518af0efa8fb37efda4d320a80167ed0d2d`).
```python
"""Reaudit archived analytical model, not measurement."""
import os, sys, resource, json, hashlib, math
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
doc=json.loads(raw)
assert doc["physical_measurement"] is False
def close(a,b):
    assert math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-8),(a,b)
print("scenario,profile,status,headroom_W,ratio_0W,ratio_1W,ratio_5W,ratio_10W,ratio_25W")
for row in doc["scenarios"]:
    e=row["electronic"]["metrics"]
    for k in ("matchedWdm","widerWdm"):
        opt=row[k]
        m=opt["metrics"]
        if e is None or m is None or row["linkGBPerToken"]==0 or opt["blocked"]:
            print(f"{row['id']},{k},excluded")
            continue
        ee=sum(e["energy"].values())
        eo=sum(m["energy"].values())
        dur=m["tokenSeconds"]*row["settings"]["tokens"]
        close(ee,e["totalJ"]);close(eo,m["totalJ"])
        close(dur,m["answerSeconds"]);close(1/m["tokenSeconds"],m["tokenRate"])
        close(e["tokenSeconds"]/m["tokenSeconds"],opt["speedupVsPcie"])
        close(eo/ee,opt["systemEnergyRatioVsPcie"])
        p=(ee-eo)/dur
        close(eo+p*dur,ee)
        ratios=[(eo+w*dur)/ee for w in (0,1,5,10,25)]
        print(f"{row['id']},{k},ok,{p:.6f},"+",".join(f"{r:.6f}" for r in ratios))
```

Actual command on Python 3.12.16: `time timeout 1800 taskset -c 0 python -I -B headroom.py > results.csv`. 0.054 s elapsed, 0.032 s user, 0.022 s sys, 1,820 B output. Affinity to one CPU asserted, 1 MiB per-output file limit, Python audit hook blocks sockets/process calls (not OS network isolation); no external data, GPU, paid call, rerun of an external workflow or changed historical evidence. Exact committed 42,490-byte input verified by SHA-1 Git blob and SHA-256.

The new variable is purely hypothetical optical-only constant power during the full answer duration, not a component measurement. For E_e, E_o and D_o archived total energies and optical answer seconds, break-even extra watts = (E_e - E_o)/D_o. Additional overhead W changes energy ratio to (E_o + W*D_o)/E_e. The audit recomputes component sums, duration, reciprocal token time, energy ratio and speedup for every eligible pair, verifies algebraic break-even closure, and preserves excluded cases. No rate or precision change.

CSV SHA-256 `b52ad6dd94436fe46f16eed16177940f0e973f551cd4e3aed0bd7e33aff9fdad`.
```csv
scenario,profile,status,headroom_W,ratio_0W,ratio_1W,ratio_5W,ratio_10W,ratio_25W
dense-link-limited,matchedWdm,ok,0.042914,0.998881,1.024954,1.129245,1.259608,1.650698
dense-link-limited,widerWdm,ok,162.207564,0.232693,0.237423,0.256345,0.279997,0.350953
dense-ingress-limited,matchedWdm,ok,-0.190754,1.005084,1.031734,1.138335,1.271586,1.671341
dense-ingress-limited,widerWdm,ok,-0.190754,1.005084,1.031734,1.138335,1.271586,1.671341
dense-controller-limited,matchedWdm,ok,-0.330172,1.008917,1.035924,1.143953,1.278990,1.684098
dense-controller-limited,widerWdm,ok,-0.330172,1.008917,1.035924,1.143953,1.278990,1.684098
dense-host-ram-limited,matchedWdm,ok,-0.330172,1.008917,1.035924,1.143953,1.278990,1.684098
dense-host-ram-limited,widerWdm,ok,-0.330172,1.008917,1.035924,1.143953,1.278990,1.684098
dense-ssd-limited,matchedWdm,ok,-0.474131,1.011995,1.037294,1.138490,1.264985,1.644470
dense-ssd-limited,widerWdm,ok,-0.474131,1.011995,1.037294,1.138490,1.264985,1.644470
dense-vram-resident,matchedWdm,excluded
dense-vram-resident,widerWdm,excluded
dense-long-context,matchedWdm,ok,-0.503866,1.013836,1.041296,1.151135,1.288434,1.700332
dense-long-context,widerWdm,ok,18.048853,0.674822,0.692839,0.764905,0.854987,1.125236
moe-tiered,matchedWdm,ok,0.045635,0.998893,1.023143,1.120143,1.241392,1.605140
moe-tiered,widerWdm,ok,1.045411,0.975335,0.998929,1.093303,1.211271,1.565176
moe-dense-control,matchedWdm,ok,0.030001,0.999274,1.023466,1.120232,1.241189,1.604061
moe-dense-control,widerWdm,ok,0.030001,0.999274,1.023466,1.120232,1.241189,1.604061
moe-with-overfetch,matchedWdm,ok,0.060386,0.998529,1.022882,1.120294,1.242059,1.607354
moe-with-overfetch,widerWdm,ok,0.762668,0.981783,1.005669,1.101215,1.220647,1.578944
dense-optical-power-failure,matchedWdm,excluded
dense-optical-power-failure,widerWdm,excluded
```

18 eligible path comparisons passed all numerical consistency assertions; four were excluded (VRAM-resident and optical-power-failure matched/wide cases). The link-limited dense matched-rate case has only 0.043 W extra power margin versus 162.208 W in the widened, link-limited scenario. Every eligible matched-rate case loses its modeled energy advantage at +1 W. Even the widened MoE-overfetch case loses at +1 W; widened long-context case loses at +25 W. Several ingress, controller, RAM and SSD-limited cases start with a negative margin. Thus even a low dynamic pJ/bit does not establish a system advantage under fixed endpoint costs. The large link-limited headroom is a consequence of the assumed long avoided host/platform runtime, not a prediction about attainable hardware efficiencies. No claims about real-world link rate, static power, BER, temperature or physical hardware. Future verified measurements must constrain these terms; no live experiment proposed.

## CI cost preflight (2026-12-22)
Public repo, approved v2 #356 on current main; #350 is ancestor with exact reviewed head and documented path-filtered absent push CI. Inspected 98 distinct workflows discovered by pull_request, push and workflow_run searches at frozen revision; pull_request_target search empty. This new research Markdown path matches Research documentation and Research Plan CI; standard ubuntu-24.04, local Python validators/tests only, no artifact/cache upload, paid external calls or new dependencies. Main push also starts Archive scientific experiment, whose discovery checks an eligible experiment workflow run and relevant changed paths; this PR changes no simulation, registry, archive or workflow and cannot schedule a registered experiment or eligible archive. Other inspected triggers require specific paths or named completed runs unrelated to these checks. Standard public runner compute is free per https://docs.github.com/en/actions/concepts/billing-and-usage . No new service, storage upload or paid fallback. No change to DARE gates, archived records or research phase status. Independent review and Main CI remain required; no manuscript proposed.
