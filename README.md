# VAHB

**Virtual Automotive HIL Bench**

MATLAB/Simulink and Python research on interface timing, quantization and passive diagnostics in a simulated adaptive cruise control (ACC) system.

VAHB is a software-only research framework inspired by hardware-in-the-loop (HIL) bench workflows. The experiments use a simulated vehicle and controller. Physical dSPACE fidelity, real-time execution and automotive safety have not been validated.

## What this portfolio shows

- A simplified closed-loop architecture with a passive monitor.
- Report-derived results for delay, quantization and diagnostic window experiments.
- A Python script that checks the included summary tables and regenerates the figures.
- A short [engineering case study](VAHB_Portfolio_Summary.pdf).

![Simplified VAHB architecture](figures/architecture.png)

The monitor observes delivered signals. It does not change the controller commands in this architecture.

## Selected findings

### Delay and reference behaviour

The E01 reference comparison reported zero maximum MATLAB/Simulink mismatch for the tested scenario. The consolidated launcher was subsequently run for E01. Other profiles have earlier experiment evidence, with launcher reruns still incomplete.

![E02 delay sweep](figures/e02_delay.png)

In the E02 equilibrium-start sweep, full-run gap RMSE rose from 0.2272 m at zero added delay to 0.2626 m with 100 ms on both paths. Input-only and output-only curves coincide in this configuration. Results depend on the modeled controller and timing.

### Quantization

![E05 quantization comparison](figures/e05_quantization.png)

E05 isolates input and command conversion. In the tested 8-bit case, the maximum gap difference from the reference was approximately 0.454 m for input conversion and 0.036 m for command conversion. The vertical scale is logarithmic.

### Passive diagnostics

E06 examined bias, stuck values, dropout and stale replay. Fresh timestamps can accompany incorrect measurements. E07 also showed that an equilibrium stuck value can be indistinguishable from the healthy signal with the available observations.

![E09 diagnostic windows](figures/e09_windows.png)

E09 compares healthy alarm occupancy at a 0.75 m/s threshold. Noise levels are means across 20 seeds. The 8-bit input replay is deterministic. Wider windows reduced alarms for the tested noise cases and increased occupancy for the 8-bit replay.

E10 further compared candidates on paired offline replays. With higher noise, 12-bit input and a 200 ms window at 0.75 m/s, reported healthy occupancy was approximately 0.001667%, while slow-ramp fault occupancy was 6.2125%. A brief alarm does not establish sustained fault identification.

## Reproduce the portfolio figures

From this directory, using Python 3:

```bash
python -m pip install -r requirements.txt
python tools/render_figures.py
python tools/build_summary.py
python -m unittest discover -s tests
```

The first script checks table structure and regenerates PNG and SVG figures from the included summary values. The second rebuilds the PDF case study. The tests check the included tables and assets. These tools do not run MATLAB, simulate the vehicle or re-audit the raw experiment traces.

## Evidence and limits

The plotted coordinates were transcribed from the figures in the VAHB Research Report v1.0, with an evidence cutoff of 30 October 2026. E10 values come from the report's candidate table. See [Evidence notes](EVIDENCE.md) for definitions and provenance. The source experiments and raw traces are outside this portfolio package.

The study covers a limited longitudinal scenario, a single modeled controller and selected faults. It has no physical ECU, electrical I/O, validated CAN timing or production-code execution. The original MATLAB dashboard runtime remains unvalidated. No safety or compliance conclusion is claimed.

## Licensing

No license is selected for this portfolio package. Confirm the intended terms and third-party permissions before distributing it.
