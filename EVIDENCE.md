# Evidence notes

## Source and method

The numerical values in `data/` are summary values from the VAHB Research Report v1.0, with an evidence cutoff of 30 October 2026. E02, E05 and E09 values were transcribed from the report's plotted coordinates. E10 values were transcribed from its candidate table. The figures in this package were generated from those CSV files using `tools/render_figures.py`.

These are reconstructed summary plots. They are not raw traces, MATLAB screenshots or fresh simulation results. The source report describes prior MATLAB runs and independent Python audits. The portfolio package does not independently reproduce those runs or audit their raw data.

## Experiment notes

| Experiment | Evidence shown | Interpretation |
|---|---|---|
| E01 | Reported maximum reference mismatch of zero; launcher completed for E01 | Agreement for the tested software scenario only |
| E02 | Equilibrium-start delay sweep, full-run gap RMSE in metres | Input-only and output-only results coincide under the tested static controller and timing |
| E05 | Maximum gap difference from the reference in metres | Input, command and coupled conversion are compared separately |
| E06 / E07 | Reported fault cases and observability findings | Freshness cannot prove value correctness; some faults are unobservable |
| E09 | Healthy alarm occupancy at 0.75 m/s | Noise curves average 20 seeds; the 8-bit replay is deterministic |
| E10 | Four candidates under higher noise and 12-bit conversion | Paired offline replay results do not establish closed-loop mitigation or safety |

## Metric definitions

- Gap RMSE is the root mean square of actual gap minus desired gap over the reported interval.
- Maximum gap difference compares the tested trajectory with the reference trajectory.
- Alarm occupancy is the percentage of evaluated samples with an alarm in the specified interval. It differs from the fraction of runs with a new alarm.
- E10 compares fault-window alarms against matched healthy replays. Its reported occupancy values are not detection probabilities.

## Scope

The modeled plant, timing, conversion ranges and faults are constructed assumptions. Results depend on those settings. No identified physical bench has been measured, and the reported checks do not establish real-time or safety performance.
