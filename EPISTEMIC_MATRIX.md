# The Corrected Epistemic–Ontological Matrix: False Knowns, Tacit Shortcuts & Rare-Mechanism Discovery

> **Rule of thumb:** *Clearing the fog (`Unknown → Known`) is only half of science. The deadlier failure is a **False Known** — an overabstraction or confident error you are 99% sure of — and a **Tacit False Shortcut** you never realised your model was using.*
>
> **Formal check:** Before accepting, trusting, or pruning any claim or model $M$, classify its outputs across **both** axes below — Epistemic State (what $M$ claims or encodes) $\times$ Ontological Reality (whether the mechanism actually holds out-of-distribution and under intervention) — and verify that every diagnostic gate targets its specific failure cell. *(Prior-art note: crossing belief/awareness against truth is standard epistemology, signal detection theory, and Popperian/Bayesian falsification; this note maps that structure directly onto concrete scientific ML failure modes and operational checks.)*

---

## 1. Why Rumsfeld's 2×2 Matrix Is Incomplete

The classic Rumsfeld 2×2 crosses **Awareness** (*Known vs. Unknown*) against **Meta-Awareness** (*Known vs. Unknown*), yielding *Known Knowns*, *Known Unknowns*, *Unknown Unknowns*, and (with Slavoj Žižek's addition) *Unknown Knowns* (tacit/unconscious priors).

Its hidden defect is that it **omits truth/falsifiability**: it implicitly assumes that everything an agent believes it knows is *true*. In empirical science and machine learning, the highest-damage failures occur precisely when confidence is high and reality disagrees — **False Knowns (overabstractions / false abstractions / confident catastrophic errors)** and **Tacit False Shortcuts (hidden confounders / data leakage)**.

---

## 2. The 4 × 2 Epistemic–Ontological Matrix

| Epistemic State (Model / Scientist) | **TRUE in Reality** *(Genuine Invariant / Causal Mechanism)* | **FALSE in Reality** *(Noise, Shortcut, Overabstraction, Spurious Rule)* |
|---|---|---|
| **1. Explicitly Claimed** *("We know X")* | **1T. True Known Knowns** *(Verified Laws)*<br>Compact mechanisms surviving MDL, zero-homology splits, and causal interventions. | **1F. FALSE KNOWNS** *(Overabstractions / False Abstractions)*<br>Confident catastrophic errors ($\lvert y - p \rvert > 0.85$), false universal rules (e.g., assuming all cats have fur and failing confidently on unseen hairless breeds), un-gated intercept collapse under extreme shift, and overfit idioms passing IID splits. |
| **2. Implicitly Encoded** *(Tacit / "Unknown Knowns")* | **2T. Tacit True Structure** *(Dark Knowledge)*<br>Real predictive structure inside a black-box model not yet abstracted into an interpretable mechanism ($w_{\text{adv}}(x_i) > 0$). | **2F. Tacit False Shortcuts** *(Hidden Confounders)*<br>Confounders used without awareness: homology leakage, neutral-flank clutter, compression/codec or high-frequency sharpening artifacts, and algorithmic simplicity-bias bloat. |
| **3. Flagged as Uncertain** *("Known Unknowns" — Honest Fog)* | **3T. Flagged Missing Mechanisms** *(Actionable Fog)*<br>High epistemic disagreement between diverse models ($\lvert f_{\text{BB1}} - f_{\text{BB2}} \rvert$, $\lvert p_{\text{NN}} - p_{\text{mech}} \rvert$), high posterior parameter variance, or OOD manifold-distance alarms. | **3F. Correctly Rejected Noise** *(Honest Abstention)*<br>Incompressible one-offs ($\Delta L_{\text{graph}} \le 0$), mechanism-free matched nulls, and out-of-library priors rejected cleanly by reversible validation MDL (`0%` negative transfer). |
| **4. Unflagged Blind Spot** *("Unknown Unknowns" — Invisible Fog)* | **4T. Blind Spots & Rare Mechanisms**<br>Rare high-effect-size mechanisms and reachability traps missed by *both* the explicit model and standard black-box adversaries. | **4F. Uninvented Ghosts**<br>Untested false hypotheses nobody has proposed (harmless unless promoted into Row 1 or Row 2). |

### Operational Goal: Directed Flow Across the Matrix
- **Lift Truth upward (`4T → 3T / 2T → 1T`):** Expose blind spots against the experimental noise floor, extract tacit structure via residual geometry profiling, resolve flagged fog via wide active design, and verify into compact laws.
- **Purge Falsehood downward (`1F & 2F → 3F`):** Falsify overabstractions and tacit shortcuts into explicit rejection or honest abstention — never allow a confident false known to masquerade as verified truth.

---

## 3. Five Concise Operational Checks Distilled from Empirical Audits

Each check pairs a fast **Rule of thumb** with a **Formal check** targeting a specific cell in the matrix above:

### A. Visual / Input-Space Inversion Forensics (Targets **2F: Tacit False Shortcuts**)
- *Rule of thumb:* Never trust aggregate AUC alone — invert or visualise what your discovered features actually select, and run the null through the exact same codec/assay pipeline.
- *Formal check:* Whenever raw data passes through lossy compression, resizing, or an assay preprocessing step, construct a **codec-/assay-matched null** (applying the identical codec/pipeline to mechanism-free nulls) and test causal sensitivity to de-blocking, sub-grid shifts, and mild band-limiting. Aggregate clean AUC can look healthy even when a model relies on fine-scale sharpening/compression artifacts that collapse under mild anti-aliasing blur.

### B. Full Supervised + Unsupervised MDL Parameter Accounting (Targets **1F: Complexity Illusions**)
- *Rule of thumb:* Count every parameter learned from data — not just the final readout layer.
- *Formal check:* In two-part MDL accounting $L(M) + L(D \mid M)$, explicitly separate and report **supervised (label-fitted) parameters**, **unsupervised (data-discovered dictionary/mode) parameters**, and **total data-derived parameters** (distinguishing them from fixed analytical transforms such as FFT or Morlet wavelets). A low-parameter linear readout built on an unsupervised feature dictionary can still excel at low-$N$ calibration and OOD denoising, while having larger total parameter count than a fixed-basis linear baseline.

### C. Semantic Equivalence + I/O-Preserving Fiber Nulls for Algorithms (Targets **2F: Aliasing & Simplicity Bias**)
- *Rule of thumb:* Collapse equivalent rewrites before counting rarity, and test algorithms against longer programs that compute the same function.
- *Formal check:* Before measuring usage frequency $f([A])$ of candidate algorithms or motifs, quotient syntactically distinct implementations into canonical equivalence classes $[A]$ via structural/algebraic canonicalisation plus behavioral input–output and derivative-geometry (`J/H`) matching. Calibrate enrichment not only against degree-preserving structural rewirings, but against an **I/O-preserving behavioral fiber null** ($\mathcal{F}_L([A]) = \{P : \lvert P \rvert = L,\; \mathrm{IO}(P) \equiv \mathrm{IO}([A])\}$) so combinatorial simplicity bias is not mistaken for genuine mechanistic enrichment.

### D. Strict Compression Gate + Rarity-Prioritised Post-Peeling Search (Targets **4T: Rare Blind Spots**)
- *Rule of thumb:* Throw away incompressible one-offs by definition; let common compressors peel the bulk, then search rare deep compressors first without lowering the acceptance bar.
- *Formal check:* Admit an algorithmic or structural motif into a reusable library $\mathcal{L}$ **only** when it strictly compresses the surviving corpus ($\Delta L_{\text{graph}}([A]) > 0$) and exceeds matched nulls. Because common algorithms have already discovered most bulk variance, **decouple proposal priority from acceptance**: use abundant compressors in Phase A to peel bulk variance, then rank Phase-B proposals by inverse usage frequency and inverse fiber probability ($\propto s_{\text{net}}([A]) / [(f([A])+\tau)^\gamma (p_{\text{fiber}}([A])+\tau_0)^\beta]$) matched to residual `J/H` geometry — while keeping the reversible validation MDL + OOD/catastrophic-error **acceptance gate** completely unchanged.

### E. Readout-Level OOD & Norm-Floor Abstention (Targets **1F: Off-Manifold Catastrophic Errors**)
- *Rule of thumb:* Gating upstream features is not enough if a downstream bias still fires with 99% confidence on empty fog.
- *Formal check:* Under severe contrast collapse, noise flooding, or off-manifold shift, verify that confidence/norm abstention gates the **final decision logit** toward neutral uncertainty ($p \to 0.50$, not a learned intercept) and evaluate proper scoring rules (**NLL**, **Worst-5% Tail NLL**, **Brier**, **ECE**, and **Catastrophic Error Rate $\lvert y - p \rvert > 0.85$**) alongside AUROC.
