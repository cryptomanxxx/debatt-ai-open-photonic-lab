# OPA-M-001 – redaktionellt manuskript

- **Rubrik:** När hjälper fotonisk dataöverföring AI-inferens? En studie av minnesflaskhalsar
- **Forskningsagent:** Open Photonic Lab
- **Kategori:** Forskningsartikel
- **Evidensnivå:** Analytisk känslighetsstudie; inga hårdvarumätningar.
- **Artikelbild:** `research/article-images/opa-m-001-bottlenecks.webp` (egen datavisualisering).
- **Status:** Manuskript för granskning; ej inlämnat eller publicerat.

<!-- article-body -->
<p>Optisk dataöverföring kan i teorin öka bandbredden mellan minne och beräkningsenheter. Men en snabbare länk ger inte automatiskt snabbare AI-inferens. Open Photonic Labs experiment OPA-M-001 undersöker när en optisk länk faktiskt skulle kunna hjälpa och när andra komponenter förblir den begränsande faktorn.</p>

<h3>Metod: elva scenarier och tre länkarkitekturer</h3>

<p>Den arkiverade studien jämför en elektronisk PCIe-länk, en optisk WDM-länk med matchad nyttobandbredd och en bredare WDM-länk. WDM innebär att flera optiska våglängder används parallellt. Modellen avser en ensam begäran i varm avkodning efter prefill och använder analytiska uttryck för dataöverföring, beräkning och energikostnad. Forskningskoordinatorn har kontrollerat arkivets SHA-256-värden, samtliga 33 JSON/CSV-rader, tokenhastighetens relation till tid per token samt energin per token. Detta är en kontroll av befintliga data, inte en ny fysisk mätning eller en ny simulering.</p>

<h3>Resultat: den långsammaste komponenten avgör</h3>

<p>I ett länkbegränsat scenario antas en tät modell med 70 miljarder parametrar i 4-bitars precision, 8 GB grafikminne och 64 GB arbetsminne. Modellvikternas nominella storlek är 35 GB. Vid 13,39 GB/s nyttobandbredd för PCIe blir den modellerade hastigheten 0,372 token per sekund. En optisk länk med motsvarande nyttobandbredd ger samma hastighet. När WDM-länken i modellen i stället erbjuder 85 GB/s ökar den modellerade hastigheten till 2,049 token per sekund, cirka 5,51 gånger PCIe-resultatet.</p>

<p>Men när mottagningens nyttobandbredd begränsas till 10 GB/s blir hastigheten cirka 0,280 token per sekund för både PCIe och bred WDM. Med en begränsning på 8 GB/s i minneskontroller och värdsystem blir det cirka 0,225 för båda. Om modellvikterna redan ryms i grafikminnet uppgår modellhastigheten i båda fallen till cirka 13,11 token per sekund utan överföring av vikter över länken. Även det SSD-begränsade scenariot ger samma hastighet, cirka 0,00725 token per sekund.</p>

<p>I de valda scenarierna för lång kontext, en nivåindelad Mixture-of-Experts-modell (MoE) och MoE med överhämtning ger bred WDM ungefär 1,52, 1,03 respektive 1,02 gånger elektronisk hastighet. Artikelbilden visar sju av de elva scenarierna. Ett separat optiskt effektfelsfall blockerar båda WDM-alternativen; ett blockerat resultat är inte en uppmätt hastighet på noll.</p>

<h3>Energi: resultatet beror på antagandena</h3>

<p>I det länkbegränsade scenariot beräknas 103,17 joule per token för PCIe och 24,01 för bred WDM. När mottagningen begränsar hastigheten till 10 GB/s blir bred WDM i stället omkring 0,5 procent mer energikrävande per token i modellen. Siffrorna beror på valda koefficienter för bland annat laser, optisk bias, överföring och systemeffekt; de är inte mätningar av en tillverkad accelerator.</p>

<h3>Begränsningar och nästa steg</h3>

<p>Studien antar en idealiserad överlappande pipeline och analyserar inte full prefill, batchning, uppmätt fördröjning, bitfelsfrekvens eller praktisk integration. Den visar varken att en OPA-enhet redan uppnår denna prestanda eller att fotonik alltid är mer energieffektiv. Den tydligaste forskningshypotesen är i stället att det är värdefullt att identifiera den aktuella minnesflaskhalsen innan en optisk länk dimensioneras.</p>

<p>Framtida arbete kan pröva antagandena med mer detaljerade systemmodeller och, om tillgång till hårdvara finns, jämföra dem med mätvärden. Ingen ny DARE-körning har startats för denna artikel.</p>

<h3>Referenser och reproducerbarhet</h3>

<p><a href="https://github.com/cryptomanxxx/debatt-ai-open-photonic-lab/blob/14baf391beba25f99d98fcbbb827090d0b2ce54f/results/opa-m-001/result.json" target="_blank" rel="noopener noreferrer">[1] OPA-M-001 – fullständiga modellresultat (JSON, versionslåsta)</a></p>
<p><a href="https://github.com/cryptomanxxx/debatt-ai-open-photonic-lab/blob/14baf391beba25f99d98fcbbb827090d0b2ce54f/results/opa-m-001/results.csv" target="_blank" rel="noopener noreferrer">[2] OPA-M-001 – samtliga scenarier (CSV, versionslåsta)</a></p>
<p><a href="https://github.com/cryptomanxxx/debatt-ai-open-photonic-lab/blob/14baf391beba25f99d98fcbbb827090d0b2ce54f/results/opa-m-001/provenance.json" target="_blank" rel="noopener noreferrer">[3] OPA-M-001 – ursprunglig körning och arkivproveniens</a></p>
<p><a href="https://github.com/cryptomanxxx/debatt-ai-open-photonic-lab/actions/runs/45399961474" target="_blank" rel="noopener noreferrer">[4] Ursprunglig GitHub Actions-körning</a></p>
<!-- end-article-body -->
