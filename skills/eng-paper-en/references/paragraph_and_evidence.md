# English paragraphs, technical language, and evidence

## Plan paragraphs by question

| Where | One question per paragraph | Useful progression |
| --- | --- | --- |
| Abstract | What problem was addressed, with what evidence and outcome? | Specific bottleneck → intervention → evaluation setting → principal result and scope. Select claims first, then compress. |
| Introduction | Which constraint prevents a known approach from working here? | Physical problem → relevant family of approaches → documented limitation under a named condition → contribution tied to a test. Give a separate paragraph to a second limitation only if it motivates a separate contribution. |
| Model or control | What must the reader know to implement or check this relation? | Mechanism or control objective → diagram or signal path → frames, inputs and assumptions → equation → interpretation. Reserve a new paragraph for a change of model, scale, or operating mode. |
| Setup | Which differences between cases permit the comparison? | Platform and data source → common settings → changed factor and baseline → evaluation window, metric, and number of trials. Distinguish samples, runs, and independent specimens. |
| Results | What did this comparison establish? | Claim or reading orientation → precise visual evidence → exception or secondary metric → narrow inference. Use a new paragraph when a new metric answers a different engineering question. |
| Discussion | What explanation survives the evidence, and where would it fail? | Observation → possible mechanism → corroboration or competing explanation → condition limiting the inference. Compare with literature only after matching measurement definitions and scales. |
| Conclusion | What can the reader take forward? | Main contribution and verified result → applicability → unresolved question if relevant. Avoid introducing an unreported metric. |

In an existing draft, underline each topic sentence, annotate each remaining sentence as definition, evidence, explanation, qualification, or transition, and move sentences that support another question. Group related claims around a shared comparison, not around the number of figures. Short transitions can carry the previous paragraph's variable or unresolved question into the next one.

## Choose verbs that match the evidence

- Use *we model/define/derive* for present-text mathematical work, past tense for tests you ran, and present tense for what a figure or equation contains. Use active voice when the actor matters, especially for choices such as freezing parameters and selecting baselines. Use passive voice when the process or specimen is the subject.
- Name the measured quantity. Distinguish *roll excursion* from *attitude stability*, *body acceleration RMS* from *comfort*, *residual footprint depth* from *peak penetration*, and *tracking error* from *stability*. Use “reduced” only with a clear comparator.
- Report *from X to Y* for endpoints, *by X%* for relative change, and *by X percentage points* for a difference between percentages. Check the denominator, direction, unit, and analysis window. Use *statistically significant* only with a stated inferential analysis.
- Use *coincided with*, *was consistent with*, or *may reflect* for association or plausible interpretation. Use *attributed to* or *caused by* when a controlled variation or other direct evidence supports the mechanism. If the mechanism is unknown, state what measurement would distinguish explanations when that helps the discussion.
- Give the data source near the claim. “The model predicts”, “the rig measurements show”, and “in hardware trials we observed” communicate different evidence. A run selected to illustrate a waveform cannot establish the mean over repeats.

## Write around the figure, not through its legend

| Visual | What prose should do |
| --- | --- |
| Apparatus photo, signal diagram, free-body diagram | State its role, orient the reader on the frame or path, then follow the signal, load, or energy across the relevant blocks. Refer to the first equation that uses the depicted variable. |
| Multi-panel waveform | Give the comparison and shared time origin. Identify the peak, onset, settling interval, reversal, or persistent offset on the named panel. Check the companion signal on the same window before suggesting a mechanism. |
| Frequency response | State the input and output, frequency range and target band. Separate peak attenuation from peak shift and check for amplification outside the target band. A PSD estimated from a run and a frequency response are different quantities. |
| Load–penetration / hysteresis loop | Define loading direction and the zero or preload reference. Distinguish slope change, peak force, unloading and residual displacement. Attribute regime changes only when the evidence warrants it. |
| Sweep, ablation or comparison table | Explain the decision the reader can make from the comparison. For an ablation, state what was removed or frozen and what stayed fixed. For sweep curves, name the control variables and flag exceptions. |
| Photo sequence or terrain traversal | Name the verified task and mark the selected sequence as representative if applicable. Use time traces or complete trial summaries to support magnitude, dispersion, or success rate. |

Use a finding-first opening for a straightforward comparison. A first sentence that orients the reader to unfamiliar panels or an equation-bearing diagram is appropriate when it enables the claim in the next sentence. The caption defines the plotted quantities, panels, conditions, and any bands or markers. The prose states the conclusion and connects evidence across panels. The full numerical comparison can stay in the table.

## Worked edits

The examples below use fictional inputs for practice. Replace all their values and conditions with the user's evidence.

**Time trace is single-run, table aggregates repeats.** Given one rig trace in Fig. 3(a), each trial’s peak and their spread across three repeats in Table I, and the simultaneous travel trace in Fig. 3(b):

- Weak: “Fig. 3 shows that the active system is significantly better.”
- Revised: “During the bump test, the active controller reduced peak body acceleration in the representative run from 3.1 to 2.4 m/s² (Fig. 3a). The suspension approached its travel limit during the same interval (Fig. 3b). Table I reports the trial-level peaks and their spread across three repeats.” Do not generalize the illustrated reduction to all runs without the table.

**Contact mechanism is uncertain.** Given a simulated force plateau that coincides with increasing penetration, and no state variable for bond breakage:

- Revised: “In the simulation, the normal force levelled off while penetration continued to increase (Fig. 4b). The force trace identifies the onset of a plateau. Resolving whether compaction or the contact-law force cap governs this regime requires the corresponding internal state or a controlled comparison.” The plot alone does not support a grain-scale causal claim.

**Revision checklist.** Read the topic sentences alone, trace each result to a panel or source, compare caption and prose for notation and operating conditions, then check that synthesis and limitations do not expand the evidence scope. Check class-specific source practices in [LaTeX workflow](latex_workflow.md).

## Common cases that need a second reading

| Case | Paragraph structure | Evidence that changes the wording |
| --- | --- | --- |
| Calibration and held-out prediction | Introduce the fitted channels and parameters in Methods. In Results, present a fit diagnostic and then separate predictions with fixed parameters. | A different time segment from the same run may leave leakage. Confirm the split unit and whether parameters, thresholds or preprocessing were changed after seeing test data. |
| Fair baseline and ablation | Explain why the baseline answers the comparison. State what is changed or removed, then report the affected metric and any unaffected or worse one. | Unequal actuator limits, tuning budgets, time windows or safety exclusions limit the strength of the comparison. Compare like conditions or explain the mismatch. |
| Component and whole-platform claims | Start with the component-level question, then introduce the integration test and its new inputs or constraints in a new paragraph. | A component fixture or a simulated numerical reference can support that level of comparison. Whole-system hardware performance needs whole-system evidence. |
| Negative or mixed result | Open with the regime in which agreement or improvement fails. Use a figure or table to locate the discrepancy. Then state what narrower finding still holds. | Qualify a proposed mechanism and identify any independent measurement or alternative explanation. Preserve failed trials and adverse metrics when they are relevant. |
| Figure statistic or spread band | Identify whether the panel is one trace, across-trial mean, median, or aggregate. Say what the band represents and what counts toward n. | Sample points within a trace do not establish trial count. SD, SEM, quantiles and confidence intervals describe different quantities. Report them as supplied. |
| Design or frequency-domain comparison | Identify the excitation, response, target band and held-constant plant or controller. Explain one benefit and its constraint or adverse response. | Do not infer a transfer function from an output spectrum or an entire system benefit from a single channel. Coordinate the definition of a peak with the data window and any frequency weighting. |

### Example: a comparison that changes by regime

Given synthetic facts: a fitted snow model traces the calibration curve at lower loads, underpredicts force at higher loads on three independent specimens with frozen parameters, and has no direct microstructure measurements. A defensible pair of sentences is:

> The fitted model follows the lower-load calibration curve (Fig. 6a). With parameters fixed, the predicted force is lower than the measured force at higher loads for all three held-out specimens (Fig. 6b). The discrepancy limits the model's use at higher loads. The present measurements do not identify the responsible grain-scale process.

Keep the visual assignment explicit. The prior fit is a diagnostic, the comparisons on new specimens define the prediction claim, and any explanation for the mismatch stays conditional.

### Second-pass review

1. Mark each sentence in the intended output as definition, protocol, observation, calculation, inference, or limitation. Trace every quantitative observation to a supplied value and its comparison.
2. Check the basis of each result: one trace versus independent repeats, fitted versus held-out, simulation versus physical evidence, and endpoint versus percentage change.
3. Walk through figures, tables and equations as a reader. Confirm each callout reaches the exact panel, row or labeled equation that carries the claim, and check that caption and text use the same terms and units.
4. Return the requested scope. Identify only gaps that block interpretation or could change the conclusion. If values or visuals are missing, give an evidence-bounded draft and mark what is still needed.

### Reporting a result that depends on the analysis window

Name the primary window before reporting a fitted slope, peak, RMS or settling time. If startup, first contact or a damaged sensor channel was excluded, state what was excluded and why. If both analyses are available, use the full trace to locate the excluded interval, then report what changes when it is removed. Reserve a general rate-dependence claim for trends that survive the stated analysis choices or are explicitly limited to one regime.

For example, given a synthetic penetration study whose steep low-speed feature disappears after excluding the initial seating interval, write: “The low-speed force peak is present in the full insertion record (Fig. 4a), but it is absent once the seating interval is removed (Fig. 4b). The estimates in Table II use the post-seating interval.” A seating artifact or a material transition may explain the difference. Resolving the cause requires an additional observation.

For an image-derived field, put the coordinate frame, normalization scale and averaging direction in the caption. The text can then compare a region, a transition or a discrepancy. See the [material-test readings](paper_examples_extended.md#material-tests-image-derived-fields-and-regimes).

### Synthesis from Q1/Q2 Journal Readings (2022–2026)

Cross-reading the **29 newly added Q1/Q2 articles** (*Science Robotics*, *IEEE T-RO*, *IEEE/ASME TMECH*, *Mechanism and Machine Theory*, *Mechanical Systems and Signal Processing*, *IEEE T-IE*, *IEEE T-CST*, *Vehicle System Dynamics*, *IEEE TVT*, *The Cryosphere*, *Cold Regions Sci. Technol.*, *Journal of Glaciology*, *IEEE RA-L*, *J. Terramechanics*) highlights six empirical conventions that sharpen both anti-AI restraint and evidence rigor:

1. **Quantify physical bottlenecks upfront instead of vague challenge prose**: State depth reflectance failures (`snow`, `vegetation`, `water`), mud water/solid ratio (`0.35`, `12 cm` depth), snowpack thickness limits (`>= 5x` max sinkage), or cold-vs.-warm temperature reversals (`-10 °C` vs. `-2 °C`) directly in the opening setup or motivation.
2. **Stage validation ladders without collapsing layers**: Separate bench identification -> indoor or quarter-car HIL (`~30%` reduction, `< 1.1 ms` latency) -> outdoor/unstructured field bounds (`< 1 deg` attitude) or full-vehicle simulation projections (`40%–45%`) across distinct clauses.
3. **Disaggregate suspension/control metrics by excitation class and phase**: Report bump (`77.41%`), sinusoid (`52.52%`), and random ISO Class-B (`56.92%`) separately rather than averaging, and separate takeoff, flight, and landing/reconfiguration phases cleanly.
4. **Convert black-box or switched control gains into physical stability/boundary rules**: Project learned policies onto Skyhook/ADD boundaries, pair mode-switching laws with dwell-time multiple Lyapunov stability bounds, or quantify upstream tire/correlation-length sensitivity via residual diagnostics.
5. **Document negative covariate findings and regime inversions candidly**: State explicitly which target metric terrain covariates fail to predict (e.g., slope-scale snow stability metrics vs. density/modulus) without sliding into defensive CYA hedging.
6. **Report trade-offs and actuator bounds alongside headline wins**: Keep anchored-wheel overload oscillations, reduced tuning coefficients, mass-to-payload ratios, and constrained-travel trade-offs visible next to primary RMS gains.
