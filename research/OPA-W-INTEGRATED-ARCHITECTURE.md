# Integrated Photonic AI Memory and Accelerator (OPA + OPA-W)

2026-12-16 | Debatt-AI Open Photonic Lab | Research concept, not fabricated hardware.

## Objective
Investigate whether billions of AI weights can remain stationary in nonvolatile optically accessible cells and directly participate in matrix-vector multiplication (MVM). This supplements [OPA-W roadmap](OPA-W-ROADMAP.md) and [OPA-M roadmap](OPA-M-ROADMAP.md); existing research gates remain unchanged. No new experiment, fabrication, purchase or paid execution is authorized.

## Functional architecture
```mermaid
flowchart TD
 W[Programming laser or electrical heaters] --> S[Addressing and write isolation]
 S --> M[Nonvolatile weight tiles]
 L[Compute and read laser or comb] --> I[Input modulation and WDM routing]
 I --> M
 M --> D[Optical reduction and photodetectors]
 D --> E[ADC and CMOS control]
 E --> S
 E --> H[Electronic activations, KV cache and nonlinearities]
```
OPA-W tiles can constitute the mathematical core of OPA rather than a separate weight delivery device. A laser/comb supplies input light; modulators encode activations; splitters and routing distribute signals to programmed weight cells; optical or electronic reductions and photodetection produce outputs. CMOS supplies drivers, calibration, scheduling, DAC/ADC, intermediate storage and digital operations. OPA-M remains the electronic-memory optical transport research track.

## Write, read and compute
| Function | Candidate implementation | Constraint |
|---|---|---|
| Write | Pulsed laser, integrated VCSEL array, or electrical microheater | Addressing, pulse energy, thermal isolation, endurance |
| Read | Low-power calibrated optical probe | Read disturbance, detector noise, drift |
| Compute | Modulated laser or frequency comb with WDM | Signal budget, coherence, channel isolation, wall-plug energy |

Three functions do not imply three physical lasers. A separate programming source and shared read/compute source are a proposed long-term option; dedicated read source is optional. Electrical programming could remove the write laser. External sources are acceptable for initial validation; integrated III-V sources and VCSEL arrays are conditional design goals, not requirements.

## Cell and arithmetic
Candidate stack: substrate / oxide / Si or SiN waveguide / functional material patch (e.g. GST or other PCM). Optical pulses or electrical heating alter the material state; information resides in that state, not in persistent photons. Probe light samples the resulting complex optical response.

For an ideal intensity-encoded cell, P_out = T(w) P_in. Illustrative four-bit mapping: q = 0..15, T = q/15. This is not a calibrated PCM transfer function; sixteen reliably distinguishable states are a research target. Signed weights/inputs need differential or other explicit encoding, with normalization and independent summation. Coherent field interference cannot be treated as arbitrary linear intensity summation. WDM enables parallel lanes subject to spectral response and crosstalk.

## Planar and 3D options
```mermaid
flowchart TD
 A[Optional integrated programming source] --> B[Layer selection and routing]
 B --> C[Weight and compute tile layer 3]
 B --> D[Weight and compute tile layer 2]
 B --> E[Weight and compute tile layer 1]
 C --> F[Detectors and reductions]
 D --> F
 E --> F
 F --> G[CMOS and package]
```
Start with planar cells and arrays, then compare tiled chiplets and stacked layers. A laser array above a stack does not automatically address lower layers: vertical optical couplers, electrical vias, layer selection, thermal isolation, heat removal, alignment and yield require explicit models. A separate photonic compute layer is optional; colocated memory and compute is preferred for the direct MVM hypothesis. 3D NAND and HBM are analogies, not evidence that optical stacking is feasible.

## Scaling worksheet
Let N be weight count, b usable bits per weight, a effective area in square micrometres per independently programmable weight (including required signed encoding if applicable), L number of equally populated layers.
- Ideal equivalent decimal GB = N*b/8e9.
- Ideal projected area in mm² = N*a/(1e6*L).
- Equivalent square side in mm = sqrt(area).
- Weights per layer = N/L.

Examples at 4 bits, a=10 µm², L=16 (hypothetical):
| Weights | Capacity GB | Area mm² |
|---|---:|---:|
| 1B | 0.5 | 625 |
| 7B | 3.5 | 4375 |
| 70B | 35 | 43750 |

These exclude additional routing, laser, detection, redundancy, packaging and controller overhead. A fixed area across precision levels is an assumption. No claim of single-chip billion-weight feasibility; partition into chiplets and account for intertile traffic. Compare 1, 10 and 100 µm² and 1–128 layers as sensitivity scenarios, not process specifications.

## Evidence and limits
Guo et al., Integrated photonic computing-in-memory with 2D-addressable VCSELs arrays for phase change materials actuation, Optics Express, 13 July 2026, [DOI](https://doi.org/10.1364/OE.596616), [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/42596115/). The abstract reports a 32×32 VCSEL array flip-chip integrated with a SiN-SOI GST memory bank, over 70 optical levels within 11 dB and parallel DFT, DCT and convolution via WDM. This is third-party experimental evidence, not Debatt-AI hardware, not proof of 1024 independently validated weight cells or six effective bits in full AI inference. Full-text parameter extraction remains pending.
Feldmann et al., [Parallel convolutional processing using an integrated photonic tensor core](https://doi.org/10.1038/s41586-020-03070-1), Nature (2021), existing roadmap literature lead.

## Validation and system boundaries
First physical demonstrator: isolated nonvolatile cell; measure transmission/phase, programming, retention, drift, precision, endurance, disturbance and energy. Then existing roadmap gates: addressable array, parallel readout, signed MVM, modular/3D architecture, million-weight scaling, billion-weight feasibility. Compare against electronic digital and analog/hybrid baselines at matched model quality, latency, throughput and energy/token. Include lasers at wall plug, converters, drivers, detectors, static power, calibration, write amortization, optical losses, cooling and host. Attention, KV cache, normalization and nonlinearities remain system requirements. No fully optical transformer or energy advantage is established.

## Long-term design goals
Integrated programming source or electrical alternative; shared read/compute source with optional comb; 4–8 usable bits as conditional target; WDM/spatial multiplexing; heterogeneous CMOS; modular chiplets and optional multilayer photonics; billions of weights at system level. PIXEurope collaboration would seek materials characterization, process integration, PIC fabrication and measurements; access and institutional eligibility remain unresolved.

## Interactive teaching companion
[Standalone architecture explorer](../web/opa-w-architecture/index.html) illustrates modes, cell transmission and geometric scaling. It is not a physical simulation or experimental result.
