# Intrinsic Dimensionality Estimates Across Biological Scales (vs. Fundamental Physics)

> *Status: literature synthesis and order-of-magnitude estimates, not a completed measurement audit. Empirical estimates of intrinsic dimension depend strongly on the estimator (PCA, TWO-NN, Isomap, Fisher spectrum), distance metric, noise floor, and perturbation range (F35, F41).*

## 1. Core finding: why biology sits between fundamental physics and combinatorial intractability

The cycle–budget advantage of wide active learning ([THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md)) requires intrinsic dimension $k$ strictly smaller than ambient dimension $X$ ($k \ll X$). Across the empirical literature, biological systems consistently satisfy $k \ll X$, **but with a critical two-regime structure** that separates them from fundamental physics:

1. **Bulk / soft-mode dimension ($k_{\text{bulk}}$, capturing ~80–90% of variance):** Typically **$k_{\text{bulk}} \sim 3\text{--}30$**, driven by physical constraints, stoichiometry conservation, sloppy parameter spectra, and evolutionary canalisation (Gutenkunst et al., 2007; Transtrum et al., 2015; Heimberg et al., 2016; Russo et al., 2025).
2. **Predictive / engineering dimension ($k_{\text{pred}}$, reaching assay reproducibility across unseen perturbations and contexts):** Typically **$k_{\text{pred}} \sim 10^1\text{--}10^3$**, because biological variance spectra are **heavy-tailed / power-law** (Stringer et al., 2019). The remaining 10–20% of variance lives in hundreds of rare, context-specific, and non-additive mechanisms.

In fundamental physics, exact symmetries and renormalisation-group flow collapse both bulk and predictive behaviour onto **$k \sim 1\text{--}26$** universal parameters. In biology, **$k_{\text{bulk}}$ looks physics-like, while $k_{\text{pred}}$ is 1–3 orders of magnitude larger**—still vastly compressed relative to ambient $X \sim 10^4\text{--}10^{12}$, yet far too information-rich for 3–5 verbal concepts.

---

## 2. Scale-by-scale dimensionality table

| Domain / layer | Ambient dimension $X$ | Bulk intrinsic dim $k_{\text{bulk}}$ (~80–90% var) | Predictive dim $k_{\text{pred}}$ (engineering / tail) | Status & key literature basis |
|---|---|---|---|---|
| **Fundamental physics (baseline)** | Continuous fields / $10^{23}$ particles | **1–3** (order parameters near criticality) | **1–26** (e.g., Standard Model free parameters) | *Established.* Exact symmetries & RG universality collapse microscopic DOF. |
| **Protein conformational ensemble (single domain)** | $3N_{\text{atoms}} \sim 10^3\text{--}10^4$ | **2–10** (essential collective modes / folding coordinates) | **10–100** (allosteric loops, side-chain & ligand-induced states) | *Measured in MD/NMR* (Amadei et al., 1993; Das et al., 2006; Russo et al., 2025; `MDIntrinsicDimension`, 2026); $k_{\text{pred}}$ *author estimate*. |
| **Single TF–DNA binding specificity** | $4^L \sim 10^5\text{--}10^{12}$ ($L \approx 8\text{--}20$ bp) | **10–40** (mononucleotide PWM) | **30–200** (dinucleotides, DNA shape, flanking/steric & cooperative dimers) | *Measured* for PWM/dinucleotide models (Stormo, 2000; Jolma et al., 2013); higher-order cooperativity *estimate*. |
| **Cis-regulatory code (enhancer × cellular context)** | Sequences × contexts ($\gg 10^{12}$ ambient) | **5–30** (active TFs per enhancer / local cell-type state) | **$10^2\text{--}10^3$** (across ~1,600 human TFs, chromatin state, co-factors, spacing/steric interactions) | *Author estimate* grounded in human TF catalogue (~1,600 TFs; Lambert et al., 2018) and transcriptomic manifold studies. |
| **Biochemical / signalling pathway models** | $10^1\text{--}10^3$ kinetic parameters | **3–10** (stiff Fisher-information combinations) | **10–50** (under novel drug/genetic perturbations that excite sloppy directions) | *Measured* across 17 systems biology models (Gutenkunst et al., 2007; Transtrum et al., 2015). |
| **Single-cell transcriptome & cell state** | $10^4\text{--}2\times 10^4$ genes | **5–30** (differentiated cells lower than progenitors; stoichiometry-constrained) | **$50\text{--}300$** (rare sub-states, cell-cycle/signalling history, perturbation-specific responses) | *Measured* for $k_{\text{bulk}}$ (Heimberg et al., 2016; NAR 2025 `gkaf805`; eLife 2026 stoichiometry conservation); $k_{\text{pred}}$ *estimate*. |
| **Genotype–phenotype fitness landscape (microbial)** | $10^3\text{--}10^4$ genes / millions of variants | **5–15** (e.g., ~8 latent traits in yeast across 45 environments) | **20–200** (environment-specific & idiosyncratic epistatic terms) | *Measured* in yeast & *E. coli* (Kinsler et al., 2020; Russo et al., 2025). |
| **Neural population dynamics (cortex)** | $10^4\text{--}10^8$ neurons | **5–20** (task-constrained motor/cognitive manifolds) | **Power-law / unbounded** ($\lambda_n \propto n^{-\alpha}$, $\alpha \approx 1.04$ in mouse V1; grows with stimulus complexity) | *Measured* (Gao et al., 2017; Stringer et al., 2019; Jazayeri & Ostojic, 2021). |
| **Whole-organism physiology & clinical trajectory** | $10^5+$ molecular + organ + environmental variables | **5–20** (major physiological/frailty axes) | **$10^2\text{--}10^3+$** (individual history, comorbidities, unobserved latent state) | *Author estimate*; likely **fog-limited** (non-destructive state readout gap) rather than purely data-limited. |

---

## 3. Implications for experimental and modelling scale

1. **Compressibility holds almost everywhere ($k_{\text{pred}} \ll X$),** which is why wide active learning beats exhaustive $m^X$ enumeration by many orders of magnitude.
2. **Bulk low-dimensionality ($k_{\text{bulk}} \sim 10$) is a trap if mistaken for $k_{\text{pred}}$:**
   - Standard dimensionality-reduction pipelines (PCA, UMAP, TWO-NN) on unperturbed or narrowly perturbed observational data estimate $k_{\text{bulk}}$—they systematically miss **sloppy directions** that only become stiff under new perturbations (Transtrum et al., 2015) and **rare/long-tailed mechanisms** buried in the noise floor (F33, F41).
   - Reaching engineering accuracy (predicting unseen perturbations and compositions) requires measuring and modelling into the $k_{\text{pred}} \sim 10^2\text{--}10^3$ tail, not stopping at the top 10 principal components.
3. **Why intrinsic dimension is not a static constant:** As shown in cell differentiation (NAR, 2025) and cortical activity (Stringer et al., 2019), $k$ depends on developmental potency, perturbation diversity, and measurement resolution. Estimating $k$ therefore requires reporting **the perturbation distribution, the estimator, and the error tolerance** at which $k$ is defined (avoiding F35/F41).

---

## References

- Amadei, A., Linssen, A. B. M., & Berendsen, H. J. C. (1993). Essential dynamics of proteins. *Proteins: Structure, Function, and Bioinformatics*, 17(4), 412–425.
- Das, P., Moll, M., Stamati, H., Kavraki, L. E., & Clementi, C. (2006). Low-dimensional, free-energy landscapes of protein-folding reactions by nonlinear dimensionality reduction. *PNAS*, 103(26), 9885–9890.
- Gao, P., Trautmann, E., Yu, B., Santhanam, G., Ryu, S., Shenoy, K., & Ganguli, S. (2017). A theory of multineuronal dimensionality, dynamics and measurement. *bioRxiv* 214262.
- Gutenkunst, R. N., Waterfall, J. J., Casey, F. P., Brown, K. S., Myers, C. R., & Sethna, J. P. (2007). Universally sloppy parameter sensitivities in systems biology models. *PLOS Computational Biology*, 3(10), e189.
- Heimberg, G., Bhatnagar, R., El-Samad, H., & Thomson, M. (2016). Low dimensionality in gene expression data enables the accurate extraction of transcriptional programs from shallow sequencing. *Cell Systems*, 2(4), 239–250.
- Jazayeri, M., & Ostojic, S. (2021). Interpreting neural computations by examining intrinsic and embedding dimensionality of neural activity. *Current Opinion in Neurobiology*, 70, 113–120.
- Jolma, A., Yan, J., Whitington, T., Toivonen, J., Nitta, K. R., Rastas, P., Morgunova, E., Enge, M., Taipale, M., Wei, G., Palin, K., Vaquerizas, J. M., Vincentelli, R., Luscombe, N. M., Hughes, T. R., Lemaire, P., Ukkonen, E., Kivioja, T., & Taipale, J. (2013). DNA-binding specificities of human transcription factors. *Cell*, 152(1–2), 327–339.
- Kinsler, G., Geiler-Samerotte, K., & Petrov, D. A. (2020). Fitness variation across subtle environmental perturbations reveals local modularity and global pleiotropy of adaptation. *eLife*, 9, e61271.
- Lambert, S. A., Jolma, A., Campitelli, L. F., Das, P. K., Yin, Y., Albu, M., Chen, X., Taipale, J., Hughes, T. R., & Weirauch, M. T. (2018). The human transcription factors. *Cell*, 172(4), 650–665.
- Russo, M., Husain, K., & Murugan, A. (2025). Soft modes as a predictive framework for low-dimensional biological systems across scales. *Annual Review of Biophysics*, 54 (PMC12079786).
- Stormo, G. D. (2000). DNA binding sites: representation and discovery. *Bioinformatics*, 16(1), 16–23.
- Stringer, C., Pachitariu, M., Steinmetz, N., Carandini, M., & Harris, K. D. (2019). High-dimensional geometry of population responses in visual cortex. *Nature*, 571, 361–365.
- Transtrum, M. K., Machta, B. B., Brown, K. S., Daniels, B. C., Myers, C. R., & Sethna, J. P. (2015). Perspective: Sloppiness and emergent theories in physics, biology, and beyond. *Journal of Chemical Physics*, 143(1), 010901.
- *The intrinsic dimension of gene expression during cell differentiation* (2025). *Nucleic Acids Research*, 53(16), gkaf805 (PMC12401001).
- *MDIntrinsicDimension: Dimensionality-based analysis of collective motions in biomolecular trajectories* (2026). *Journal of Chemical Information and Modeling*, 66(5), 2443 (PMC12977056).
- *Revealing global stoichiometry conservation architecture in cells* (2026). *eLife*, 101485 (PMC13078787).
