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

## 3. Epistasis, 3D spatial limits, and expected extra bits

### Empirical epistasis scale in gene expression and proteins
- **Yeast promoters (de Boer et al., 2020; Vaishnav et al., 2022):** Across 100M random 80-bp yeast promoters, an additive/billboard biochemical model predicts **>85% of variance ($r^2 \approx 0.858$)** on native promoter fragments. Deep sequence models capturing pairwise and nonlinear interactions lift prediction to **$r \approx 0.960$ ($r^2 \approx 0.922$)**—cutting remaining error by **~45%**. Thus ~85% of variance is additive, while **~6–10% of total variance (nearly half the residual error)** is non-additive/epistatic.
- **Human cis-regulatory elements (Sahu et al., 2022; Jolma et al., 2015):** Across random DNA libraries spanning ~100× the human genome in human cells, TFs act predominantly additively with weak motif grammar (Sahu et al., 2022). Direct TF–TF cooperative binding is **sparse** (~315 composite heterodimers out of ~9,400 pairs tested in CAP-SELEX, i.e., **~3%**; Jolma et al., 2015), yet where specific composite motifs or chromatin/pioneer gates occur they have **large, switch-like local impact**.
- **Protein and TF-binding domains (Husain & Murugan, 2020; Park et al., 2024; Zhou et al., 2022):** Main effects + **2nd-order (pairwise)** interactions typically explain **>95–98%** of genetic variance; 3rd-order epistasis is small in global variance (e.g., **~2%** of total variance in an ancient TF DNA-binding domain, with only 5% of possible 3rd-order terms entering the 99% variance set; Park et al., 2024).

### Why 3D space caps higher-order epistasis
In 3D Euclidean space, steric packing limits how many molecules or residues can make direct simultaneous physical contact (3D kissing number = 12; along a 1D DNA double helix of 10.5 bp/turn, direct TF–TF steric/cooperative contacts are largely confined to adjacent or phase-aligned neighbours). Consequently:
- **Direct physical $m$-body epistasis** is sparse at $m = 2$ ($p_2 \sim 1\text{--}5\%$) and sharply rarer at $m \ge 3$ ($p_3 \ll p_2$).
- Apparent all-order epistasis in measurements is mostly **global nonlinearity** $g(\sum_i w_i x_i)$ (e.g. transcriptional saturation, folding $\Delta G$, chromatin threshold) or **mediator-hub coupling**, which compresses into far fewer bits than an arbitrary $m$-body tensor.

### Expected extra bits required for epistasis
For $k$ active components and $s_m = p_m \binom{k}{m}$ active $m$-order interactions out of $M_m = \binom{k}{m}$, specifying *which* interactions exist plus their parameters/geometry ($b_m$ bits each) costs by Shannon source coding (Cover & Thomas, 2006):

$$\Delta B_m \approx s_m \left(\log_2 \frac{e}{p_m} + b_m\right)$$

| Component | Regime (example: human cis-regulation) | Expected information cost | Impact profile |
|---|---|---|---|
| **Additive 1st-order ($B_1$)** | $k \approx 1{,}600$ TFs × ~100 bits/PWM + weights | **$\sim 1.6 \times 10^5$ bits** | ~80–90% of global variance |
| **Global nonlinearity ($\Delta B_{\text{global}}$)** | Scalar/low-dim link $g(\sum w_i x_i)$ (saturation, chromatin) | **$\sim 10\text{--}50$ bits** | Absorbs most apparent "global epistasis" |
| **Sparse pairwise ($\Delta B_2$)** | Genome-wide: $p_2 \approx 0.01\text{--}0.03 \Rightarrow s_2 \sim 1\text{--}4\times 10^4$, $b_2 \approx 12\text{--}20$ bits; single cell type ($k \approx 150 \Rightarrow s_2 \sim 200$) | **$\sim 2\times 10^5\text{--}10^6$ bits** (genome-wide); **$\sim 4\times 10^3\text{--}10^4$ bits** (per cell type) | ~1–6× additive bits; critical for ~45% of residual error & steric/dimer composability |
| **Sparse 3rd-order ($\Delta B_3$)** | Rare ternary complexes ($s_3 \sim 10^2\text{--}10^3$, addressing + geometry ~30–40 bits/triple) | **$\sim 3\times 10^3\text{--}4\times 10^4$ bits** | Negligible in global $R^2$, **high local impact** on specific enhancers/variants |

**Key takeaway:** Sparse 3D-constrained epistasis adds roughly **1–6× the bits of the additive model**—*not* a combinatorial $2^k$ explosion. However, because rare interactions carry high local impact (sign epistasis, switch-like enhancers, variant effects), global $R^2$ hides them while local VEP and composability fail without them.

---

## 4. Framing complexity: bits vs. states vs. dimensions

Use **bits** as the primary currency of learning and experimental scale, and treat **dimension ($k$)** and **states ($S$)** as derived projections for specific questions:

| Quantity | What it measures best | Where it misleads |
|---|---|---|
| **Bits ($B$, description length / mutual information)** — *primary* | Total information a model or campaign must acquire; directly unifies continuous parameters, discrete sparse addressing ($\log_2 \binom{M}{s}$), priors, and sample/cycle lower bounds ($R \ge B / I_{\text{cycle}}$). Handles heavy-tailed / power-law spectra cleanly without an arbitrary rank cutoff. | Requires specifying precision / error tolerance $\epsilon$ (rate–distortion). |
| **Dimension ($k$)** | Geometric degrees of freedom to perturb simultaneously in experimental design (avoiding OFAT blindness; [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md)). | Unstable under power-law or sloppy spectra (depends on eigenvalue cutoff and perturbation range). |
| **States ($S = 2^H$)** | Counting distinguishable outcomes and pigeonhole / cycle lower bounds ($N \le b^R$; `concept_compression_loses_distinctions`). | Exponential in $k$ ($m^k$); raw state counts dramatically overstate complexity when states arise from a low-bit compositional rule (F41). |

---

## 5. Implications for experimental and modelling scale

1. **Compressibility holds almost everywhere ($k_{\text{pred}} \ll X$, and $B_{\text{total}} \ll \log_2 m^X$),** which is why wide active learning beats exhaustive $m^X$ enumeration by many orders of magnitude.
2. **Bulk low-dimensionality ($k_{\text{bulk}} \sim 10$) is a trap if mistaken for $k_{\text{pred}}$:**
   - Standard dimensionality-reduction pipelines (PCA, UMAP, TWO-NN) on unperturbed or narrowly perturbed observational data estimate $k_{\text{bulk}}$—they systematically miss **sloppy directions** that only become stiff under new perturbations (Transtrum et al., 2015) and **rare/long-tailed epistatic mechanisms** buried in the noise floor (F33, F41).
   - Reaching engineering accuracy (predicting unseen perturbations, 1-bp VEP, and compositions) requires measuring and modelling into the $k_{\text{pred}} \sim 10^2\text{--}10^3$ tail and the $\sim 10^5\text{--}10^6$-bit sparse pairwise layer.
3. **Why intrinsic dimension is not a static constant:** As shown in cell differentiation (*NAR*, 2025) and cortical activity (Stringer et al., 2019), $k$ depends on developmental potency, perturbation diversity, and measurement resolution. Estimating $k$ or $B$ therefore requires reporting **the perturbation distribution, estimator, and target error tolerance $\epsilon$** (avoiding F35/F41).

---

## References

- Amadei, A., Linssen, A. B. M., & Berendsen, H. J. C. (1993). Essential dynamics of proteins. *Proteins: Structure, Function, and Bioinformatics*, 17(4), 412–425.
- Cover, T. M., & Thomas, J. A. (2006). *Elements of Information Theory* (2nd ed.). Wiley-Interscience.
- Das, P., Moll, M., Stamati, H., Kavraki, L. E., & Clementi, C. (2006). Low-dimensional, free-energy landscapes of protein-folding reactions by nonlinear dimensionality reduction. *PNAS*, 103(26), 9885–9890.
- de Boer, C. G., Vaishnav, E. D., Sadeh, R., Abeyta, E. L., Friedman, N., & Regev, A. (2020). Deciphering eukaryotic gene-regulatory logic with 100 million random promoters. *Nature Biotechnology*, 38(1), 56–65.
- Gao, P., Trautmann, E., Yu, B., Santhanam, G., Ryu, S., Shenoy, K., & Ganguli, S. (2017). A theory of multineuronal dimensionality, dynamics and measurement. *bioRxiv* 214262.
- Gutenkunst, R. N., Waterfall, J. J., Casey, F. P., Brown, K. S., Myers, C. R., & Sethna, J. P. (2007). Universally sloppy parameter sensitivities in systems biology models. *PLOS Computational Biology*, 3(10), e189.
- Heimberg, G., Bhatnagar, R., El-Samad, H., & Thomson, M. (2016). Low dimensionality in gene expression data enables the accurate extraction of transcriptional programs from shallow sequencing. *Cell Systems*, 2(4), 239–250.
- Husain, K., & Murugan, A. (2020). Physical constraints on epistasis. *Molecular Biology and Evolution*, 37(10), 2865–2874.
- Jazayeri, M., & Ostojic, S. (2021). Interpreting neural computations by examining intrinsic and embedding dimensionality of neural activity. *Current Opinion in Neurobiology*, 70, 113–120.
- Jolma, A., Yan, J., Whitington, T., Toivonen, J., Nitta, K. R., Rastas, P., Morgunova, E., Enge, M., Taipale, M., Wei, G., Palin, K., Vaquerizas, J. M., Vincentelli, R., Luscombe, N. M., Hughes, T. R., Lemaire, P., Ukkonen, E., Kivioja, T., & Taipale, J. (2013). DNA-binding specificities of human transcription factors. *Cell*, 152(1–2), 327–339.
- Jolma, A., Yin, Y., Nitta, K. R., Dave, K., Popov, A., Taipale, M., Enge, M., Kivioja, T., Morgunova, E., & Taipale, J. (2015). DNA-dependent formation of transcription factor pairs alters their binding specificity. *Nature*, 527, 384–388.
- Kinsler, G., Geiler-Samerotte, K., & Petrov, D. A. (2020). Fitness variation across subtle environmental perturbations reveals local modularity and global pleiotropy of adaptation. *eLife*, 9, e61271.
- Lambert, S. A., Jolma, A., Campitelli, L. F., Das, P. K., Yin, Y., Albu, M., Chen, X., Taipale, J., Hughes, T. R., & Weirauch, M. T. (2018). The human transcription factors. *Cell*, 172(4), 650–665.
- Park, Y., Metzger, B. P. H., & Thornton, J. W. (2024). Epistasis facilitates functional evolution in an ancient transcription factor. *eLife*, 12, RP88737 (PMC11105156).
- Russo, M., Husain, K., & Murugan, A. (2025). Soft modes as a predictive framework for low-dimensional biological systems across scales. *Annual Review of Biophysics*, 54 (PMC12079786).
- Sahu, B., Hartonen, T., Pihlajamaa, P., Wei, B., Dave, K., Zhu, F., Kaasinen, E., Lidschreiber, K., Lidschreiber, M., Daub, C. O., Cramer, P., Kivioja, T., & Taipale, J. (2022). Sequence determinants of human gene regulatory elements. *Nature Genetics*, 54(3), 283–294.
- Stormo, G. D. (2000). DNA binding sites: representation and discovery. *Bioinformatics*, 16(1), 16–23.
- Stringer, C., Pachitariu, M., Steinmetz, N., Carandini, M., & Harris, K. D. (2019). High-dimensional geometry of population responses in visual cortex. *Nature*, 571, 361–365.
- Transtrum, M. K., Machta, B. B., Brown, K. S., Daniels, B. C., Myers, C. R., & Sethna, J. P. (2015). Perspective: Sloppiness and emergent theories in physics, biology, and beyond. *Journal of Chemical Physics*, 143(1), 010901.
- Vaishnav, E. D., de Boer, C. G., Molinet, J., Yassour, M., Fan, L., Adiconis, X., Thompson, D. A., Levin, J. Z., Cubillos, F. A., & Regev, A. (2022). The evolution, evolvability and engineering of gene regulatory DNA. *Nature*, 603, 455–463.
- Zhou, J., Wong, M. S., Chen, W.-C., Krainer, A. R., Kinney, J. B., & McCandlish, D. M. (2022). Higher-order epistasis and phenotypic prediction. *PNAS*, 119(39), e2204233119.
- *The intrinsic dimension of gene expression during cell differentiation* (2025). *Nucleic Acids Research*, 53(16), gkaf805 (PMC12401001).
- *MDIntrinsicDimension: Dimensionality-based analysis of collective motions in biomolecular trajectories* (2026). *Journal of Chemical Information and Modeling*, 66(5), 2443 (PMC12977056).
- *Revealing global stoichiometry conservation architecture in cells* (2026). *eLife*, 101485 (PMC13078787).
