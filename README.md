# 12 V synchronous boost converter

This two-layer, 24 W prototype stabilizes a 12 V automotive supply during input voltage dips. An analog feedback loop regulates the output in boost mode. At 12 V input the converter switches to bypass mode. The board also includes reverse-battery protection.

[Design report](docs/report.pdf) · [Schematics and PCB layout](hardware/schematic-and-layout.pdf) · [Parts list](hardware/bom.csv)

![Assembled converter on the lab bench with the inductor and test leads connected](docs/converter.jpg)

## Bench results

The prototype delivered about 23.9 W at both tested boost operating points. The table reproduces the demo measurements from Table 6 on page 27 of the report.

| Input | Input current | Output | Output current | Output power | Efficiency |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 6 V | 4.131 A | 12.0776 V | 1.980 A | 23.91 W | 96.48% |
| 8 V | 3.056 A | 12.0781 V | 1.979 A | 23.90 W | 97.77% |

| 6 V input | 8 V input |
| --- | --- |
| ![Output voltage and inductor current at 6 V](measurements/output-6v.png) | ![Output voltage and inductor current at 8 V](measurements/output-8v.png) |
| [Scope data at 6 V](measurements/output-6v.csv) | [Scope data at 8 V](measurements/output-8v.csv) |

Channel 3 shows output voltage and channel 4 shows inductor current. The scope captures are separate acquisitions from the demo readings above. The [measurements folder](measurements) also contains PWM, gate-drive and switch-node captures. Each CSV begins with channel names and units, followed by 2,000 timestamps. A few channel readings in the switching captures are blank. Treat those cells as missing data.

## Hardware

Open [418Project.PrjPcb](hardware/altium/418Project.PrjPcb) in Altium Designer to inspect the five schematic sheets and the 167.80 × 81.00 mm PCB. The project copy uses local file references. The original CT3151 and CT2228 component libraries and output job were unavailable.

The [fabrication exports](hardware/fabrication) include top and bottom copper, the board outline, and plated and non-plated drill files for the bare board. Solder mask, paste and silkscreen layers are absent. The parts list records the team's DigiKey order, including historical prices. See the report for lab-supplied parts and the final inductor selection.

## Simulation and control analysis

The [PLECS 5.0 models](simulation) preserve two controller revisions. Start with **v2** for the 2.5 V reference discussed in the report. **v3** initializes `Vref` to 3.1 V despite the 2.5 V label on the diagram. Both initialize the switching frequency to 200 kHz, the inductance to 50 µH and the output capacitance to 22 µF.

The [Python analysis](analysis/feedback-analysis.py) uses a separate averaged model with 80 µH, 40 µF and a 6 Ω load. Run these commands from the repository root in a Python environment.

```sh
python -m pip install -r analysis/requirements.txt
python analysis/feedback-analysis.py
```

The script writes four PDF plots to `analysis/` and prints the loop and step-response metrics. The nominal model gives a crossover frequency of 20.1 Hz and a phase margin of 89°.

## Team

Shikai Shen, Zichao Wang, Daniel Henry Suwignjo and Cixian Yang  
University of Michigan, Ann Arbor · EECS 418 Power Electronics · Fall 2026
