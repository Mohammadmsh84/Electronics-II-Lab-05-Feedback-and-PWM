# Emitter feedback, a Schmitt oscillator and pulse-width modulation

**Electronics II Laboratory · Experiment 05 · Sharif University of Technology**  
Mohammad Mahdi Shamsaei

This experiment follows three feedback paths. An emitter resistor limits bias drift, a Schmitt trigger switches a timing capacitor between two thresholds, and a resistor around a two-stage amplifier changes its gain and bandwidth. The pre-lab includes two revisions of the last amplifier. Their operating points and output plots are separated below.

[Handout](docs/handout.pdf) · [Pre-lab](docs/prelab.pdf) · [Submitted pre-lab](docs/prelab-submitted.pdf) · [Calculation notes](docs/prelab-calculations.pdf)

[Reproduction](#reproduction) · [Raw data](#simulation-data) · [Complete file index](FILES.md)

**Scope of the record.** The experiment folder contains pre-lab calculations, LTspice captures and numerical simulation data. No separate bench report or physical measurements accompanied this experiment. All voltages and timings below are calculations or simulations.

## 1. Local negative feedback in a common-emitter stage

![Figure 1 · The 5 V stage has an unbypassed emitter resistor and two 10 µF coupling capacitors.](docs/figures/handout-53.png)

*Figure 1 · The 5 V stage has an unbypassed emitter resistor and two 10 µF coupling capacitors.*

The 33 kΩ and 17 kΩ base divider has a Thévenin voltage of 1.70 V and resistance of 11.22 kΩ. Ignoring base current initially gives 1 mA in the 1 kΩ emitter resistor. With β = 100 and VBE = 0.7 V, the loaded estimate is IB = (1.7 − 0.7) / (11.22 kΩ + 101 × 1 kΩ) = 8.91 µA. The 2.5 kΩ collector resistor then places the collector at 2.772 V.

| Case | Base (V) | Emitter (V) | Collector (V) | VCE (V) | IC (mA) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Hand calculation | 1.600 | 0.900 | 2.772 | 1.872 | 0.891 |
| Simulation at 27 °C | 1.599 | 0.887 | 2.805 | 1.918 | 0.878 |
| Simulation at 50 °C | 1.596 | 0.919 | 2.725 | 1.806 | 0.910 |
| Simulation at 75 °C | 1.592 | 0.954 | 2.638 | 1.684 | 0.945 |

The resistor senses emitter current. A current increase raises the emitter voltage, reducing the base–emitter drive. Divider loading also lowers the base slightly. For fixed β, the magnitude of the base change is about 11.22 / 101 = 0.111 times the emitter change. The transistor stays in forward active operation across the three simulated temperatures because the collector remains above the base.

| Bias circuit | Operating-point results |
| :--- | :--- |
| ![Bias circuit](captures/01_Emitter_Feedback/01-bias-Circuit.png) | ![Operating-point results](captures/01_Emitter_Feedback/01-bias.png) |

| Temperature sweep circuit | Temperature dependence |
| :--- | :--- |
| ![Temperature sweep circuit](captures/01_Emitter_Feedback/01-temperature-Circuit.png) | ![Temperature dependence](captures/01_Emitter_Feedback/01-temperature-Simulation.png) |

| 1 kHz transient circuit | LTspice input and output |
| :--- | :--- |
| ![1 kHz transient circuit](captures/01_Emitter_Feedback/01-transient-Circuit.png) | ![LTspice input and output](captures/01_Emitter_Feedback/01-transient-Simulation.png) |

![The saved ngspice data give about 48.02 mVpp of inverted output for a 20 mVpp input, a gain magnitude of 2.40 V/V.](Results/01_transient.png)

*The saved ngspice data give about 48.02 mVpp of inverted output for a 20 mVpp input, a gain magnitude of 2.40 V/V.*

## 2A. Relaxation oscillator

The ADTL082 runs from ±12 V. Two 100 kΩ resistors feed half of the output to the non-inverting input. The output goes high until the capacitor reaches the upper threshold. It then goes low until the capacitor reaches the lower threshold. The separation between the two switching levels supplies hysteresis.

![Figure 2 · Oscillator with a variable timing resistance and positive feedback.](docs/figures/handout-60.png)

*Figure 2 · Oscillator with a variable timing resistance and positive feedback.*

With C = 10 nF and R = 1 kΩ + RV, an ideal symmetric output gives a half-period of RC ln(3). At RV = 1 kΩ, the resulting period is 43.94 µs and the frequency is 22.76 kHz. The [simulated timing table](Results/02a_oscillator_summary.csv) includes finite switching times and unequal output levels.

| RV | Ideal period (µs) | Simulated period (µs) | Frequency (kHz) | High time as % of period |
| ---: | ---: | ---: | ---: | ---: |
| 0 Ω | 21.97 | 25.50 | 39.22 | 48.70 |
| 500 Ω | 32.96 | 36.56 | 27.35 | 48.64 |
| 1 kΩ | 43.94 | 47.60 | 21.01 | 48.63 |

At the 1 kΩ setting the simulated output plateaus are +11.804 V and −10.718 V. The corresponding thresholds are +5.902 V and −5.359 V. The two capacitor ramps consequently take slightly different times. The recorded LTspice timing commands failed in the oscillator and resistance sweep logs. The values above come from the supplied ngspice waveform analysis.

| Oscillator schematic | Capacitor and output response |
| :--- | :--- |
| ![Oscillator schematic](captures/02_Schmitt_PWM/02a-Oscillator-Circuit.png) | ![Capacitor and output response](captures/02_Schmitt_PWM/02a-Oscillator-Simulation.png) |

| RV sweep setup | Change in period across the sweep |
| :--- | :--- |
| ![RV sweep setup](captures/02_Schmitt_PWM/02a-RV-sweep-Circuit.png) | ![Change in period across the sweep](captures/02_Schmitt_PWM/02a-RV-sweep-Simulation.png) |

![Numerical oscillator trace. Follow the capacitor voltage from one threshold crossing to the next.](Results/02a_waveform.png)

*Numerical oscillator trace. Follow the capacitor voltage from one threshold crossing to the next.*

## 2B. Pulse-width modulation

![Figure 3 · A 5 V peak, 100 Hz sine drives the capacitor node through a 5 kΩ resistor.](docs/figures/handout-61.png)

*Figure 3 · A 5 V peak, 100 Hz sine drives the capacitor node through a 5 kΩ resistor.*

The capacitor receives current from both the output and the modulating source u. Its slope obeys C × dVc/dt = (Vo − Vc) / R + (u − Vc) / 5 kΩ. Over one switching interval, u changes slowly. The effective time constant is (R ∥ 5 kΩ) × C. A positive input shortens the charge toward the upper threshold and lengthens the return to the lower threshold.

Measure the high time from a rising edge to the next falling edge and the period between consecutive rising edges. Duty cycle is high time divided by that local period. Both quantities vary over the 10 ms input cycle.

| Input phase | Rising edge (ms) | High time (µs) | Period (µs) | Duty cycle |
| :--- | ---: | ---: | ---: | ---: |
| Positive peak | 542.457 | 20.67 | 59.89 | 34.51% |
| Near zero | 544.984 | 25.86 | 52.72 | 49.04% |
| Negative peak | 547.449 | 36.23 | 57.56 | 62.95% |

| PWM circuit | LTspice modulation and switching trace |
| :--- | :--- |
| ![PWM circuit](captures/02_Schmitt_PWM/02b-PWM-Circuit.png) | ![LTspice modulation and switching trace](captures/02_Schmitt_PWM/02b-PWM-Simulation.png) |

![Three pulses from the saved waveform. Shading marks the high interval measured from each rising edge.](analysis/pwm-periods.svg)

*Three pulses from the saved waveform. Shading marks the high interval measured from each rising edge.*

![Duty cycle and local period over the input cycle. Compare the three selected pulses with the full progression.](Results/02b_PWM_duty_period.png)

*Duty cycle and local period over the input cycle. Compare the three selected pulses with the full progression.*

The [pulse-by-pulse data](Results/02b_PWM_pulses.csv) and [three selected intervals](Results/02b_PWM_summary.csv) preserve the edge measurements.

## 3. Global feedback in a two-stage amplifier

![Figure 4 · Original 8 V circuit. Compare the two sets of collector resistor values below before reproducing a run.](docs/figures/handout-74.png)

*Figure 4 · Original 8 V circuit. Compare the two sets of collector resistor values below before reproducing a run.*

The emitter resistor R4 = 2 kΩ stays connected in both states. The switchable path is R6 = 18 kΩ between the output and the emitter of Q1. A rise in output raises this emitter, reduces VBE1 and drives the first collector higher. The coupled signal increases Q2 current, tending to pull the output back down. R6 also passes DC, so reconnecting it changes the bias and the loading.

| Circuit set | R3 | R2 | Where to find it |
| :--- | ---: | ---: | :--- |
| Revised | 1 kΩ | 3.3 kΩ | [LTspice schematics and run logs](LTspice/03_TwoStage_Feedback) |
| Earlier | 3.3 kΩ | 4.7 kΩ | [Reference schematics](alternate/03_TwoStage_Feedback), numerical .cir decks and [summary](Results/03_metrics_summary.csv) |

### Revised amplifier · DC bias

| LTspice result | R6 disconnected | R6 connected |
| :--- | ---: | ---: |
| Q1 base | 5.537 V | 5.480 V |
| Q1 emitter | 4.798 V | 4.741 V |
| Q1 collector | 5.626 V | 5.571 V |
| Q1 VCE | 0.827 V | 0.830 V |
| Q2 base | 0.726 V | 0.726 V |
| Output DC level | 2.964 V | 3.228 V |

The revised collector voltage of Q1 is just above its base voltage. The margin is small, so the transient test uses 100 µV peak at 1 kHz.

| R6 off · bias setup | R6 off · DC listing |
| :--- | :--- |
| ![R6 off · bias setup](captures/03_TwoStage_Feedback/03-FB-OFF-bias-Circuit.png) | ![R6 off · DC listing](captures/03_TwoStage_Feedback/03-FB-OFF-bias-Simulation.png) |

| R6 on · bias setup | R6 on · DC listing |
| :--- | :--- |
| ![R6 on · bias setup](captures/03_TwoStage_Feedback/03-FB-ON-bias-Circuit.png) | ![R6 on · DC listing](captures/03_TwoStage_Feedback/03-FB-ON-bias-Simulation.png) |

### Revised amplifier · frequency response and impedance

The [off](LTspice/03_TwoStage_Feedback/03_FB_OFF.log) and [on](LTspice/03_TwoStage_Feedback/03_FB_ON.log) run logs store magnitude in decibels. Convert a logged magnitude x to linear units with 10^(x/20). For example, 35.027 dB gives 56.41 V/V. The lower and upper corners are where the magnitude reaches the 1 kHz value divided by √2.

| LTspice result | R6 disconnected | R6 connected |
| :--- | ---: | ---: |
| Gain magnitude at 1 kHz | 56.41 V/V | 8.443 V/V |
| Input impedance magnitude | 64.76 kΩ | 89.64 kΩ |
| Output impedance magnitude | 3,140 Ω | 421 Ω |
| Lower cutoff | 5.939 Hz | 0.909 Hz |
| Upper cutoff | 0.4714 MHz | 3.751 MHz |

The input measurement uses −V(VIN) / I(VIN). For the output measurement, set the AC input to zero and inject a unit AC current. The voltage at VOUT gives the magnitude of the impedance in ohms.

| AC circuit · off | AC circuit · on |
| :--- | :--- |
| ![AC circuit · off](captures/03_TwoStage_Feedback/03-FB-OFF-Circuit.png) | ![AC circuit · on](captures/03_TwoStage_Feedback/03-FB-ON-Circuit.png) |

| Gain · off | Gain · on |
| :--- | :--- |
| ![Gain · off](captures/03_TwoStage_Feedback/03-FB-OFF-Simulation-Gain.png) | ![Gain · on](captures/03_TwoStage_Feedback/03-FB-ON-Simulation-Gain.png) |

| Input impedance · off | Input impedance · on |
| :--- | :--- |
| ![Input impedance · off](captures/03_TwoStage_Feedback/03-FB-OFF-Simulation-RIN.png) | ![Input impedance · on](captures/03_TwoStage_Feedback/03-FB-ON-Simulation-RIN.png) |

| AC measurements · off | AC measurements · on |
| :--- | :--- |
| ![AC measurements · off](captures/03_TwoStage_Feedback/03-FB-OFF-Simulation.png) | ![AC measurements · on](captures/03_TwoStage_Feedback/03-FB-ON-Simulation.png) |

| Output injection circuit · off | Output impedance · off |
| :--- | :--- |
| ![Output injection circuit · off](captures/03_TwoStage_Feedback/03-FB-OFF-Rout-Circuit.png) | ![Output impedance · off](captures/03_TwoStage_Feedback/03-FB-OFF-Rout-Simulation.png) |

| Output injection circuit · on | Output impedance · on |
| :--- | :--- |
| ![Output injection circuit · on](captures/03_TwoStage_Feedback/03-FB-ON-Rout-Circuit.png) | ![Output impedance · on](captures/03_TwoStage_Feedback/03-FB-ON-Rout-Simulation.png) |

### Revised amplifier · transient check

| Transient circuit · off | Input · off | Output · off |
| :--- | :--- | :--- |
| ![Transient circuit · off](captures/03_TwoStage_Feedback/03-FB-OFF-transient-Circuit.png) | ![Input · off](captures/03_TwoStage_Feedback/03-FB-OFF-transient-Simulation-VIN.png) | ![Output · off](captures/03_TwoStage_Feedback/03-FB-OFF-transient-Simulation-VOUT.png) |

| Transient circuit · on | Input · on | Output · on |
| :--- | :--- | :--- |
| ![Transient circuit · on](captures/03_TwoStage_Feedback/03-FB-ON-transient-Circuit.png) | ![Input · on](captures/03_TwoStage_Feedback/03-FB-ON-transient-Simulation-VIN.png) | ![Output · on](captures/03_TwoStage_Feedback/03-FB-ON-transient-Simulation-VOUT.png) |

![Two settled cycles from the revised LTspice raw files. Each panel subtracts its own DC mean and has an independent voltage scale.](analysis/revised-transients.svg)

*Two settled cycles from the revised LTspice raw files. Each panel subtracts its own DC mean and has an independent voltage scale.*

Across 28–30 ms, the [extracted measurements](analysis/revised-transients.csv) give 11.286 and 1.689 mVpp from a 0.200 mVpp input. Their ratios are about 56.43 and 8.45, consistent with the small-signal gain measurements. Feedback lowers the gain by about 6.7 times and increases the upper cutoff by about 8 times.

### Earlier amplifier · why the results differ

Using the original 3.3 kΩ and 4.7 kΩ collector resistors, an initial forward-active hand calculation produces an impossible negative VCE1. The numerical solution puts Q1 in saturation with both junctions forward biased. Its base–collector conductance matters. A two-stage gain estimate that assumes two forward-active devices gives an unreliable phase and magnitude here. The original model gives about −179° at 1 kHz.

| Earlier ngspice result | R6 disconnected | R6 connected |
| :--- | ---: | ---: |
| Q1 VCE | 0.1076 V | 0.1075 V |
| DC output | 0.9725 V | 1.3545 V |
| Gain magnitude at 1 kHz | 70.61 V/V | 8.09 V/V |
| Input resistance | 1,334 Ω | 972 Ω |
| Output resistance | 4,382 Ω | 534 Ω |
| Lower cutoff | 15.16 Hz | 16.76 Hz |
| Upper cutoff | 0.301 MHz | 150.95 MHz |
| Transient output | 14.15 mVpp | 1.62 mVpp |

The coupling capacitors determine the low-frequency roll-off together with the impedances they see. At high frequency the model's internal capacitances and bias point dominate. The unusually high simulated 150.95 MHz corner belongs to this earlier device model and requires experimental verification.

![Earlier ngspice AC comparison with the original collector resistors.](Results/03_AC_comparison.png)

*Earlier ngspice AC comparison with the original collector resistors.*

![Earlier ngspice impedance magnitudes and DC-coupled transient outputs from the six saved CSV files.](analysis/earlier-two-stage.svg)

*Earlier ngspice impedance magnitudes and DC-coupled transient outputs from the six saved CSV files.*

<details>
<summary>Additional third-circuit captures from the submitted PDF · pages 11–18</summary>

| Page 11 · DC listing without feedback | Page 11 · bias circuit without feedback |
| :--- | :--- |
| ![Page 11 · DC listing without feedback](captures/earlier/page-11-119.png) | ![Page 11 · bias circuit without feedback](captures/earlier/page-11-121.png) |

| Page 12 · DC listing with feedback | Page 12 · bias circuit with feedback |
| :--- | :--- |
| ![Page 12 · DC listing with feedback](captures/earlier/page-12-126.png) | ![Page 12 · bias circuit with feedback](captures/earlier/page-12-128.png) |

| Page 14 · feedback AC circuit | Page 14 · open AC circuit |
| :--- | :--- |
| ![Page 14 · feedback AC circuit](captures/earlier/page-14-136.png) | ![Page 14 · open AC circuit](captures/earlier/page-14-138.png) |

| Page 14 · gain trace 1 | Page 14 · gain trace 2 |
| :--- | :--- |
| ![Page 14 · gain trace 1](captures/earlier/page-14-140.png) | ![Page 14 · gain trace 2](captures/earlier/page-14-142.png) |

![Page 14 · AC measurement listing](captures/earlier/page-14-144.png)

*Page 14 · AC measurement listing*

| Page 16 · input response 1 | Page 16 · input response 2 |
| :--- | :--- |
| ![Page 16 · input response 1](captures/earlier/page-16-165.png) | ![Page 16 · input response 2](captures/earlier/page-16-167.png) |

| Page 16 · output test with feedback | Page 16 · output test without feedback |
| :--- | :--- |
| ![Page 16 · output test with feedback](captures/earlier/page-16-169.png) | ![Page 16 · output test without feedback](captures/earlier/page-16-171.png) |

| Page 16 · output response 1 | Page 16 · output response 2 |
| :--- | :--- |
| ![Page 16 · output response 1](captures/earlier/page-16-173.png) | ![Page 16 · output response 2](captures/earlier/page-16-175.png) |

| Page 17 · feedback transient circuit | Page 17 · open transient circuit |
| :--- | :--- |
| ![Page 17 · feedback transient circuit](captures/earlier/page-17-180.png) | ![Page 17 · open transient circuit](captures/earlier/page-17-182.png) |

| Page 17 · voltage trace 1 | Page 17 · voltage trace 2 |
| :--- | :--- |
| ![Page 17 · voltage trace 1](captures/earlier/page-17-184.png) | ![Page 17 · voltage trace 2](captures/earlier/page-17-186.png) |

| Page 18 · voltage trace 3 | Page 18 · voltage trace 4 |
| :--- | :--- |
| ![Page 18 · voltage trace 3](captures/earlier/page-18-191.png) | ![Page 18 · voltage trace 4](captures/earlier/page-18-193.png) |

</details>

## Reproduction

1. In [01_Emitter_Feedback](LTspice/01_Emitter_Feedback), open the main bias schematic, then the temperature and transient schematics. In [02_Schmitt_PWM](LTspice/02_Schmitt_PWM), run the oscillator, resistance sweep and PWM separately. Keep the device models with the circuits.
2. In [03_TwoStage_Feedback](LTspice/03_TwoStage_Feedback), select the revised .asc files for bias, gain, output impedance or transient analysis. Verify R3 and R2 before comparing traces. The separate .cir files reproduce the earlier numerical model.
3. For the figures derived from saved data, restore the archives below, run `python -m pip install numpy matplotlib`, then `python plot_outputs.py`. The [plot script](plot_outputs.py) reads the original PWM and earlier amplifier CSVs as well as both revised raw transients.
4. [Simulation summary](Results/simulation_summary.json) records the numerical results. The [ngspice script](Verification/verify_with_ngspice.py) uses a shared ngspice library. Run it in a working copy because it writes new results. The [connectivity check](Verification/validate_schematics.py) covers the five [reference schematics](alternate). Its [saved results](Verification/schematic_connectivity.json) describe that set only.
5. The [TeX source](Report/Lab5_PreReport_Shamsaei.tex) is an earlier calculation template with figure slots. Use the illustrated PDFs at the top for the completed captures, including the revised third circuit.

See the [measurement status table](MEASUREMENTS.md) for LTspice commands that returned no scalar result. The original logs and waveforms are retained for comparison. The tables above identify which readings came from other analyses.

## Simulation data

The [data directory](data) contains 33 files in lossless archives. From the repository root, use Python 3.9 or later.

```bash
python restore.py --check
python restore.py
```

The first command verifies the archives against the [SHA-256 manifest](data/extracted.sha256) in memory. The second restores the files beside their matching circuits or numerical results. It stops before overwriting a different local file. Open a restored `.raw` in LTspice and select a node or branch current. The companion `.op.raw` records the operating point.

The PDFs retain the Persian explanations. The galleries include the original captures and figures extracted from the documents. Publication copies omit student numbers and personal file paths. The lab handout credits Abolfazl Rajaiyan and Soheil Moradi.
