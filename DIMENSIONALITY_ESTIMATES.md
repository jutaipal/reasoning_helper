# Intrinsic Dimensionality, Epistasis Bit-Budgets, and Biological Scale (vs. Fundamental Physics)

> *Status: literature synthesis and order-of-magnitude estimates, not a completed measurement audit. Empirical estimates of intrinsic dimension depend strongly on the estimator (PCA, TWO-NN, Isomap, Fisher spectrum), distance metric, noise floor, and perturbation range (F35, F41).*

## 1. Core finding: why biology sits between fundamental physics and combinatorial intractability

The cycle–budget advantage of wide active learning ([THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md)) requires intrinsic dimension $k$ strictly smaller than ambient dimension $X$ ($k \ll X$). Across the empirical literature, biological systems consistently satisfy $k \ll X$, **with two structural properties** that separate them from fundamental physics:

1. **Two-regime dimensionality ($k_{\text{bulk}}$ vs. $k_{\text{pred}}$):**
   - **Bulk / soft-mode dimension ($k_{\text{bulk}}$, capturing ~80–90% of variance):** Typically **$k_{\text{bulk}} \sim 3\text{--}30$**, driven by physical constraints, stoichiometry conservation, sloppy parameter spectra, and evolutionary canalisation (Gutenkunst et al., 2007; Transtrum et al., 2015; Heimberg et al., 2016; Russo et al., 2025).
   - **Predictive / engineering dimension ($k_{\text{pred}}$, reaching assay reproducibility across unseen perturbations and contexts):** Typically **$k_{\text{pred}} \sim 10^1\text{--}10^3$**, because biological variance spectra are **heavy-tailed / power-law** (Stringer et al., 2019). The remaining 10–20% of variance lives in hundreds of rare, context-specific, and non-additive mechanisms.
2. **Contingent information (why "more complex than fundamental physics" is not one axis):**
   Comparing the Standard Model's 19–26 free parameters directly against biology's $k_{\text{pred}}$ conflates **law description length** with **predictive dimension**—predicting turbulent flow or protein folding in water from first principles is not low-dimensional either. What genuinely separates biology from fundamental physics resolves into three distinct axes:
   - **Law description length:** very short in fundamental physics (~19–26 parameters).
   - **Contingent historical information (boundary conditions):** genomes encode contingent evolutionary history ($H(X) \sim 6 \times 10^9$ bits for a human genome) that does not compress into a few universal symmetries. Biology's predictive bits are large primarily because its *boundary conditions* are contingent, not because its underlying physical laws are.
   - **Computational / dynamical irreducibility:** shared by both turbulent physics and complex biological trajectories.

---

## 2. Scale-by-scale dimensionality table

| Domain / layer | Ambient dimension $X$ | Bulk intrinsic dim $k_{\text{bulk}}$ (~80–90% var) | Predictive dim $k_{\text{pred}}$ (engineering / tail) | Contingent info / status & key literature basis |
|---|---|---|---|---|
| **Fundamental physics (reference)** | Continuous fields / $10^{23}$ particles | **1–3** (order parameters near criticality) | **High** for turbulent / many-body trajectories; **1–26** *law parameters* (description length) | *Established.* Very low law description length; low contingent boundary information in symmetric regimes. |
| **Protein conformational ensemble (single domain)** | $3N_{\text{atoms}} \sim 10^3\text{--}10^4$ | **2–10** (essential collective modes / folding coordinates) | **10–100** (allosteric loops, side-chain & ligand-induced states) | *Measured in MD/NMR* (Amadei et al., 1993; Das et al., 2006; Russo et al., 2025; `MDIntrinsicDimension`, 2026); $k_{\text{pred}}$ *author estimate*. |
| **Single TF–DNA binding specificity** | $4^L \sim 10^5\text{--}10^{12}$ ($L \approx 8\text{--}20$ bp) | **10–40** (mononucleotide PWM) | **30–200** (dinucleotides, DNA shape, flanking/steric & cooperative dimers) | *Measured* for PWM/dinucleotide models (Stormo, 2000; Jolma et al., 2013); higher-order cooperativity *estimate*. |
| **Cis-regulatory code (enhancer × cellular context)** | Sequences × contexts ($\gg 10^{12}$ ambient) | **5–30** (active TFs per enhancer / local cell-type state) | **$10^2\text{--}10^3$** (across ~1,600 human TFs, chromatin state, co-factors, spacing/steric interactions) | *High contingent info* (~1,600 evolved human TFs; Lambert et al., 2018); $k_{\text{pred}}$ *author estimate*. |
| **Biochemical / signalling pathway models** | $10^1\text{--}10^3$ kinetic parameters | **3–10** (stiff Fisher-information combinations) | **10–50** (under novel drug/genetic perturbations that excite sloppy directions) | *Measured* across 17 systems biology models (Gutenkunst et al., 2007; Transtrum et al., 2015). |
| **Single-cell transcriptome & cell state** | $10^4\text{--}2\times 10^4$ genes | **5–30** (differentiated cells lower than progenitors; stoichiometry-constrained) | **$50\text{--}300$** (rare sub-states, cell-cycle/signalling history, perturbation-specific responses) | *Measured* for $k_{\text{bulk}}$ (Heimberg et al., 2016; *NAR*, 2025; *eLife*, 2026); $k_{\text{pred}}$ *estimate*. |
| **Genotype–phenotype fitness landscape (microbial)** | $10^3\text{--}10^4$ genes / millions of variants | **5–15** (e.g., ~8 latent traits in yeast across 45 environments) | **20–200** (environment-specific & idiosyncratic epistatic terms) | *Measured* in yeast & *E. coli* (Kinsler et al., 2020; Russo et al., 2025). |
| **Neural population dynamics (cortex)** | $10^4\text{--}10^8$ neurons | **5–20** (task-constrained motor/cognitive manifolds) | **Power-law / unbounded** ($\lambda_n \propto n^{-\alpha}$, $\alpha \approx 1.04$ in mouse V1; grows with stimulus complexity) | *Measured* (Gao et al., 2017; Stringer et al., 2019; Jazayeri & Ostojic, 2021). |
| **Whole-organism physiology & clinical trajectory** | $10^5+$ molecular + organ + environmental variables | **5–20** (major physiological/frailty axes) | **$10^2\text{--}10^3+$** (individual history, comorbidities, unobserved latent state) | *Author estimate*; high contingent history and likely **fog-limited** by non-destructive readout. |

---

## 3. Epistasis as dimensionality, DNA/3D geometric constraints, and expected extra bits

**Specific epistasis *is* dimensionality:** $s_m$ independent $m$-order interactions add $s_m$ new basis coordinates to the predictive space—expanding the effective dimension from $k$ to $k + \sum_{m \ge 2} s_m$ (see H8 in [PRINCIPLES_OF_HOW.md](PRINCIPLES_OF_HOW.md)). By contrast, a global nonlinearity $g(\sum_i w_i x_i)$ adds only $O(1)$ dimension (~10–50 bits) while producing apparent all-order epistasis.

### Empirical epistasis scale in gene expression and proteins
- **Yeast promoters (de Boer et al., 2020, with Author Correction 2020; Vaishnav et al., 2022):**
  - On 100M random 80-bp yeast promoters, de Boer et al. (2020) report that the pTpA+glucose billboard model trained on random DNA explains **$r^2 = 0.858$** on native yeast promoter fragments (Fig. 2e), while their fuller biochemical models predict **~94%** of expression variance on random test promoters and **~89%** on native fragments, attributing activity to TF binding plus **strand, position, DNA helical face, and chromatin context**.
  - Deep convolutional/transformer models trained on the same GPRA system reach **$r = 0.960$ ($r^2 \approx 0.922$)** on native yeast promoter test sequences ($n = 61{,}150$), a **~45% decrease in error** relative to the biochemical baseline (Vaishnav et al., 2022).
  - **Crucial qualification:** The residual gap between billboard and deep models (~3–6% of $r^2$, depending on which baseline is used) is an **upper bound** on specific pairwise/higher-order epistasis—not a direct measurement of it—because it bundles global nonlinearity, missing motifs, positional/strand/helical-face effects, and true pairwise interactions together. Separating global nonlinearity first and measuring the remaining residual is required to isolate true pairwise epistasis.
- **Human cis-regulatory elements (Sahu et al., 2022; Jolma et al., 2015):**
  - Across random DNA libraries representing ~100× the human genome in human cells, TFs act predominantly additively with weak motif grammar (Sahu et al., 2022).
  - In CAP-SELEX across 9,400 TF–TF–DNA interactions assayed, Jolma et al. (2015) detected **315 TF–TF interactions recognising 618 heterodimeric motifs** (keeping interactions and motifs distinct; F01). Crucially, $315 / 9{,}400 \approx 3.3\%$ is a **single-assay detection rate at one power, not true biological prevalence** (F23: non-detection is not absence); bit costs derived from $p_2 \approx 0.01\text{--}0.03$ should therefore be read as **lower bounds** unless calibrated for assay detection probability.
  - **Negative result from this programme:** In the Sahu random-promoter library, three successively more sensitive tests of helical phasing and spacing grammar (`grokking-testbed`: per-gap scan, phase-invariant periodogram, and a structure-based protein-angle pooling test) returned null, bounding any helical pairing rule to **<0.75% of active random-promoter sequences** (whether this transfers to evolved genomic enhancers remains open).
- **Protein and TF-binding domains (Husain & Murugan, 2020; Metzger et al., 2024; Zhou et al., 2022):**
  - In a 20-state combinatorial DMS of an ancient steroid-receptor DNA-binding domain, main effects and **2nd-order (pairwise)** interactions dominate; 3rd-order epistasis accounts for only **~2% of total variance**, with only 5% of possible 3rd-order terms entering the 99% variance set (Metzger et al., 2024).

### Geometric constraints on higher-order epistasis
- **DNA geometry vs. direct 3D contact:** Jolma et al. (2015) found that TF–TF cooperativity is **predominantly DNA-mediated** (overlapping sites and helical phasing along the 10.5 bp/turn double helix) rather than direct protein–protein contact. For direct protein–protein interfaces, 3D steric packing (cf. sphere kissing number = 12 as an illustration) restricts simultaneous multi-body contacts; along DNA, the operative constraint is local 1D/helical DNA geometry.
- **Global nonlinearity absorbs apparent higher-order epistasis:** A scalar or low-dimensional link $g(\sum_i w_i x_i)$ (transcriptional saturation, folding free energy $\Delta G$, chromatin opening threshold) generates apparent all-order epistasis at a cost of only **$\sim 10\text{--}50$ bits**, rather than an $m$-body tensor.

### Expected extra bits required for sparse epistasis
For $k$ active components and $s_m = p_m \binom{k}{m}$ active $m$-order interactions out of $M_m = \binom{k}{m}$, specifying *which* interactions exist plus their parameters/geometry ($b_m$ bits each) costs by Shannon source coding (Cover & Thomas, 2006):

$$\Delta B_m \approx s_m \left(\log_2 \frac{e}{p_m} + b_m\right)$$

Here $b_m$ depends explicitly on target precision $\epsilon$ (rate–distortion): e.g., $b_2 = b_{\text{eff}} + b_{\text{geom}}$, where $b_{\text{eff}} \approx \log_2(\text{range}/\epsilon) \approx 5\text{--}8$ bits specifies interaction strength and $b_{\text{geom}} \approx 6\text{--}10$ bits specifies relative spacing/orientation ($b_2 \approx 11\text{--}18$ bits; all pairwise totals scale linearly with $b_2$).

| Component | Regime (example: human cis-regulation, $k \approx 1{,}600$ TFs) | Expected bit cost (lower bound where $p_2$ is detection-limited) | Impact profile |
|---|---|---|---|
| **Additive 1st-order ($B_1$)** | $k \approx 1{,}600$ TFs × ~100 bits/PWM + weights | **$\sim 1.6 \times 10^5$ bits** | ~80–90% of global variance |
| **Global nonlinearity ($\Delta B_{\text{global}}$)** | Scalar/low-dim link $g(\sum w_i x_i)$ (saturation, chromatin) | **$\sim 10\text{--}50$ bits** | Absorbs most apparent "global epistasis" |
| **Dense pairwise baseline** | All $\binom{1600}{2} \approx 1.28 \times 10^6$ pairs × $b_2 \approx 15$ bits | **$\sim 1.9 \times 10^7$ bits** (~120× additive) | The real combinatorial baseline to beat |
| **Sparse pairwise ($\Delta B_2$)** | Detection-rate lower bound $p_2 \approx 0.01\text{--}0.03 \Rightarrow s_2 \sim 1.3\text{--}3.8\times 10^4$, $b_2 \approx 11\text{--}18$ bits; single cell type ($k \approx 150 \Rightarrow s_2 \sim 100\text{--}340$) | **$\sim 2\times 10^5\text{--}10^6$ bits** (genome-wide, **~1.25–6.25× additive**); **$\sim 2\times 10^3\text{--}8\times 10^3$ bits** (per cell type) | **~20–100× cheaper than dense pairwise**; critical for specific dimers, steric clashes, and composability |
| **Sparse 3rd-order ($\Delta B_3$)** | Rare ternary complexes ($s_3 \sim 10^2\text{--}10^3$, addressing $\log_2(e/p_3) + b_3 \approx 30\text{--}45$ bits/triple) | **$\sim 3\times 10^3\text{--}4.5\times 10^4$ bits** | Negligible in global $R^2$, **high local impact** on specific enhancers/variants |

---

## 4. Framing complexity: predictive bits vs. description bits vs. dimension vs. states

Use **predictive bits at tolerance $\epsilon$** ($I_\epsilon(X; Y)$) as the primary currency of learning and experimental scale—not raw description length $H(X)$—and treat **dimension ($k$)** and **states ($S$)** as task-specific projections:

| Quantity | What it measures best | Where it misleads |
|---|---|---|
| **Predictive bits ($I_\epsilon(X; Y)$)** — *primary* | Mutual information about the target outcome $Y$ needed to reach error tolerance $\epsilon$; directly bounds experimental cycles ($R \ge B_Y / I_{\text{cycle}}$), unifies parameters, sparse addressing ($\log_2 \binom{M}{s}$), and priors, and handles power-law spectra without an arbitrary rank cutoff. | Requires stating the target $Y$ and tolerance $\epsilon$ (rate–distortion). |
| **Description bits ($H(X)$)** | Total contingent information required to specify the object itself (e.g., $\sim 6 \times 10^9$ bits for a human genome). | Conflates contingent historical state with predictive complexity: $I(X; Y) \ll H(X)$ for any single phenotype $Y$. |
| **Dimension ($k$)** | Geometric degrees of freedom to perturb simultaneously in experimental design (avoiding OFAT blindness; [THEORY_OF_EXPERIMENTAL_SCIENCE.md](THEORY_OF_EXPERIMENTAL_SCIENCE.md)). | Unstable under power-law or sloppy spectra (depends on eigenvalue cutoff and perturbation range). |
| **States ($S = 2^H$)** | Counting distinguishable outcomes and pigeonhole / cycle lower bounds ($N \le b^R$; `concept_compression_loses_distinctions`). | Exponential in $k$ ($m^k$); raw state counts dramatically overstate complexity when states arise from a low-bit compositional rule (F41). |

---

## 5. Implications for experimental and modelling scale

1. **Compressibility holds almost everywhere ($k_{\text{pred}} \ll X$, and $I_\epsilon(X; Y) \ll H(X)$),** which is why wide active learning beats dense pairwise or exhaustive $m^X$ enumeration by orders of magnitude.
2. **Bulk low-dimensionality ($k_{\text{bulk}} \sim 10$) is a trap if mistaken for $k_{\text{pred}}$:**
   - Standard dimensionality-reduction pipelines (PCA, UMAP, TWO-NN) on unperturbed or narrowly perturbed observational data estimate $k_{\text{bulk}}$—they systematically miss **sloppy directions** that only become stiff under new perturbations (Transtrum et al., 2015) and **rare/long-tailed epistatic mechanisms** buried in the noise floor (F33, F41).
   - Reaching engineering accuracy (predicting unseen perturbations, 1-bp VEP, and compositions) requires measuring and modelling into the $k_{\text{pred}} \sim 10^2\text{--}10^3$ tail and the sparse pairwise layer.
3. **Why intrinsic dimension is not a static constant:** As shown in cell differentiation (*NAR*, 2025) and cortical activity (Stringer et al., 2019), $k$ depends on developmental potency, perturbation diversity, and measurement resolution. Estimating $k$ or $I_\epsilon(X; Y)$ therefore requires reporting **the perturbation distribution, estimator, and target error tolerance $\epsilon$** (avoiding F35/F41).

---

## References

- Amadei, A., Linssen, A. B. M., & Berendsen, H. J. C. (1993). Essential dynamics of proteins. *Proteins: Structure, Function, and Bioinformatics*, 17(4), 412–425.
- Cover, T. M., & Thomas, J. A. (2006). *Elements of Information Theory* (2nd ed.). Wiley-Interscience.
- Das, P., Moll, M., Stamati, H., Kavraki, L. E., & Clementi, C. (2006). Low-dimensional, free-energy landscapes of protein-folding reactions by nonlinear dimensionality reduction. *PNAS*, 103(26), 9885–9890.
- de Boer, C. G., Vaishnav, E. D., Sadeh, R., Abeyta, E. L., Friedman, N., & Regev, A. (2020). Deciphering eukaryotic gene-regulatory logic with 100 million random promoters. *Nature Biotechnology*, 38(1), 56–65. https://doi.org/10.1038/s41587-019-0315-8 (PMC6954276). Author Correction: *Nature Biotechnology*, 38, 1211 (2020), https://doi.org/10.1038/s41587-020-0665-2.
- Gao, P., Trautmann, E., Yu, B., Santhanam, G., Ryu, S., Shenoy, K., & Ganguli, S. (2017). A theory of multineuronal dimensionality, dynamics and measurement. *bioRxiv* 214262.
- Gutenkunst, R. N., Waterfall, J. J., Casey, F. P., Brown, K. S., Myers, C. R., & Sethna, J. P. (2007). Universally sloppy parameter sensitivities in systems biology models. *PLOS Computational Biology*, 3(10), e189.
- Heimberg, G., Bhatnagar, R., El-Samad, H., & Thomson, M. (2016). Low dimensionality in gene expression data enables the accurate extraction of transcriptional programs from shallow sequencing. *Cell Systems*, 2(4), 239–250.
- Husain, K., & Murugan, A. (2020). Physical constraints on epistasis. *Molecular Biology and Evolution*, 37(10), 2865–2874.
- Jazayeri, M., & Ostojic, S. (2021). Interpreting neural computations by examining intrinsic and embedding dimensionality of neural activity. *Current Opinion in Neurobiology*, 70, 113–120.
- Jolma, A., Yan, J., Whitington, T., Toivonen, J., Nitta, K. R., Rastas, P., Morgunova, E., Enge, M., Taipale, M., Wei, G., Palin, K., Vaquerizas, J. M., Vincentelli, R., Luscombe, N. M., Hughes, T. R., Lemaire, P., Ukkonen, E., Kivioja, T., & Taipale, J. (2013). DNA-binding specificities of human transcription factors. *Cell*, 152(1–2), 327–339.
- Jolma, A., Yin, Y., Nitta, K. R., Dave, K., Popov, A., Taipale, M., Enge, M., Kivioja, T., Morgunova, E., & Taipale, J. (2015). DNA-dependent formation of transcription factor pairs alters their binding specificity. *Nature*, 527, 384–388. https://doi.org/10.1038/nature15518.
- Kinsler, G., Geiler-Samerotte, K., & Petrov, D. A. (2020). Fitness variation across subtle environmental perturbations reveals local modularity and global pleiotropy of adaptation. *eLife*, 9, e61271.
- Lambert, S. A., Jolma, A., Campitelli, L. F., Das, P. K., Yin, Y., Albu, M., Chen, X., Taipale, J., Hughes, T. R., & Weirauch, M. T. (2018). The human transcription factors. *Cell*, 172(4), 650–665.
- Metzger, B. P. H., Park, Y., Starr, T. N., & Thornton, J. W. (2024). Epistasis facilitates functional evolution in an ancient transcription factor. *eLife*, 12, RP88737. https://doi.org/10.7554/eLife.88737 (PMID: 38767330; PMC11105156).
- Russo, C. J., Husain, K., & Murugan, A. (2025). Soft modes as a predictive framework for low-dimensional biological systems across scales. *Annual Review of Biophysics*, 54. https://doi.org/10.1146/annurev-biophys-081624-030543 (PMC12079786).
- Sahu, B., Hartonen, T., Pihlajamaa, P., Wei, B., Dave, K., Zhu, F., Kaasinen, E., Lidschreiber, K., Lidschreiber, M., Daub, C. O., Cramer, P., Kivioja, T., & Taipale, J. (2022). Sequence determinants of human gene regulatory elements. *Nature Genetics*, 54(3), 283–294 (PMID: 35190730; PMC8920891).
- Stormo, G. D. (2000). DNA binding sites: representation and discovery. *Bioinformatics*, 16(1), 16–23.
- Stringer, C., Pachitariu, M., Steinmetz, N., Carandini, M., & Harris, K. D. (2019). High-dimensional geometry of population responses in visual cortex. *Nature*, 571, 361–365.
- Transtrum, M. K., Machta, B. B., Brown, K. S., Daniels, B. C., Myers, C. R., & Sethna, J. P. (2015). Perspective: Sloppiness and emergent theories in physics, biology, and beyond. *Journal of Chemical Physics*, 143(1), 010901.
- Vaishnav, E. D., de Boer, C. G., Molinet, J., Yassour, M., Fan, L., Adiconis, X., Thompson, D. A., Levin, J. Z., Cubillos, F. A., & Regev, A. (2022). The evolution, evolvability and engineering of gene regulatory DNA. *Nature*, 603(7901), 455–463. https://doi.org/10.1038/s41586-022-04506-6 (PMID: 35264797; PMC8934302).
- Zhou, J., Wong, M. S., Chen, W.-C., Krainer, A. R., Kinney, J. B., & McCandlish, D. M. (2022). Higher-order epistasis and phenotypic prediction. *PNAS*, 119(39), e2204233119.
- *The intrinsic dimension of gene expression during cell differentiation* (2025). *Nucleic Acids Research*, 53(16), gkaf805 (PMC12401001).
- *MDIntrinsicDimension: Dimensionality-based analysis of collective motions in biomolecular trajectories* (2026). *Journal of Chemical Information and Modeling*, 66(5), 2443 (PMC12977056; arXiv:2511.13550).
- *Revealing global stoichiometry conservation architecture in cells* (2026). *eLife*, 101485 (PMC13078787).
