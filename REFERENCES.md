# References and verification tasks

Initial pointers; links should be checked against the specific assertions before publication as a scholarly review.

- Johnson-Laird, P. N. (2010). *Mental models and human reasoning*. PNAS 107:18243–18250. https://doi.org/10.1073/pnas.1012933107 (PMID 20956326; https://pmc.ncbi.nlm.nih.gov/articles/PMC2972923/). Reasoning by representing possibilities; motivates explicit alternatives and countermodels. Does not establish a precise natural-language expressivity threshold.
- Possible source for the project example: Jolma et al. (2013). *DNA-binding specificities of human transcription factors*. Cell 152:327–339. https://doi.org/10.1016/j.cell.2012.12.009 (PMID 23332764). Article identity verified; the exact Fig. 1b diagonal-vs-multinomial interpretation still needs author confirmation.
- Wendel, J. G. (1962), *A Problem in Geometric Probability*, Mathematica Scandinavica 11, 109–111. Random hemispheres and binomial probability.
- Gordan's theorem of alternatives / convex separation; classical linear algebra and optimisation.
- Fliege and Svaiter (2000), *Steepest descent methods for multicriteria optimization*, Mathematical Methods of Operations Research 51, 479–494. https://doi.org/10.1007/s001860000043
- Shoval et al. (2012), *Evolutionary trade-offs, Pareto optimality, and the geometry of phenotype space*, Science. https://pubmed.ncbi.nlm.nih.gov/22539553/
- Robinson (1950), *Ecological correlations and the behavior of individuals*, American Sociological Review.
- Ioannidis (2005), *Why Most Published Research Findings Are False*, PLOS Medicine. https://doi.org/10.1371/journal.pmed.0020124
- Benjamini & Hochberg (1995), *Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing*, JRSS B.
- Gelman & Loken (2013/2014), *The Garden of Forking Paths* (researcher degrees of freedom).
- Tversky, A. & Kahneman, D. (1974). *Judgment under uncertainty: Heuristics and biases*. Science 185:1124–1131. https://doi.org/10.1126/science.185.4157.1124. Economical heuristics can produce predictable systematic errors.

## Literature-search targets

- Rank deficiency, Pareto-critical set geometry and codimension; distinguish generic maps from gradients of objective families.
- Dependence of common-improvement margins on optimisation progress and effective dimension.
- Statistical power, equivalence testing and the logical difference between absence of evidence and evidence of absence.
- Collider bias, pseudo-replication, Simpson's paradox, Goodhart's law and leakage in machine learning.

## Human-like reasoning in language models

- Lampinen et al. (2024), *Language models, like humans, show content effects on reasoning tasks*: https://pmc.ncbi.nlm.nih.gov/articles/PMC11250216/
- Eisape et al. (2024), *A systematic comparison of syllogistic reasoning in humans and language models*: https://aclanthology.org/2024.naacl-long.466/

These support investigating shared reasoning patterns, not the stronger claim that training on human text uniquely causes all such errors or that current models retain every human bias. The layered architecture remains to be evaluated.

## Reasoning, hypothesis search and error costs (checked literature pointers)

- Evans, J. St. B. T. & Stanovich, K. E. (2013). *Dual-process theories of higher cognition: Advancing the debate*. Perspectives on Psychological Science 8:223–241. https://doi.org/10.1177/1745691612460685. Distinguishes rapid default processing and higher-order hypothetical reasoning; does not prove the proposed multi-agent architecture.
- Wason, P. C. (1960). *On the failure to eliminate hypotheses in a conceptual task*. Quarterly Journal of Experimental Psychology 12:129–140. https://doi.org/10.1080/17470216008416717. Demonstrates how a confirmatory search may leave plausible but incorrect rules unchallenged.
- Klayman, J. & Ha, Y.-W. (1987). *Confirmation, disconfirmation, and information in hypothesis testing*. Psychological Review 94:211–228. https://www.stats.org.uk/statistical-inference/KlaymanHa1987.pdf . Important nuance: positive tests can be efficient and informative under some conditions; select discriminating tests rather than reflexively opposing every hypothesis.
- Green, D. M. & Swets, J. A. (1966). *Signal Detection Theory and Psychophysics*. Wiley. https://books.google.com/books/about/Signal_detection_theory_and_psychophysic.html?id=oHV9AAAAMAAJ . Separates discriminability from decision criterion; motivates asymmetric stage-specific loss functions rather than a single threshold.
- Altman, D. G. & Bland, J. M. (1995). *Absence of evidence is not evidence of absence*. BMJ 311:485. https://doi.org/10.1136/bmj.311.7003.485. Supports preserving hypotheses when evidence is underpowered or imprecise.
- Croskerry, P. (2003). *Cognitive forcing strategies in clinical decisionmaking*. Annals of Emergency Medicine 41(1):110–120. https://doi.org/10.1067/mem.2003.22. Motivates compact, situation-triggered cognitive forcing rules to interrupt intuitive errors; paired here with formal checks to prevent over-generalisation.
- Gigerenzer, G. & Gaissmaier, W. (2011). *Heuristic decision making*. Annual Review of Psychology 62:451–482. https://doi.org/10.1146/annurev-psych-120709-145346. Shows fast-and-frugal heuristics succeed when matched to environmental structure (ecological rationality) and fail outside those boundary conditions, supporting pairing every rule of thumb with an explicit formal check.

## Error overestimation, post-selection inference, and tampering (F42)

- Shewhart, W. A. (1931). *Economic Control of Quality of Manufactured Product*. Van Nostrand. Introduces the distinction between common-cause (inherent random system) variation and special-cause (assignable defect) variation, motivating control limits before intervening.
- Deming, W. E. (1986). *Out of the Crisis*. MIT Center for Advanced Engineering Study / MIT Press. Formalises *tampering* and the Funnel Experiment: reacting to common-cause variation in a stable process amplifies error (compensating for the previous independent deviation doubles variance; other reactive rules diverge).
- Ioannidis, J. P. A. (2008). *Why most discovered true associations are inflated*. Epidemiology 19(5):640–648. https://doi.org/10.1097/EDE.0b013e31818131e7. Shows that even true findings crossing a discovery or significance threshold suffer Winner's Curse and "vibration of effects," systematically inflating apparent severity.
- Gelman, A. & Carlin, J. (2014). *Beyond power calculations: Assessing Type S (sign) and Type M (magnitude) errors*. Perspectives on Psychological Science 9(6):641–651. https://doi.org/10.1177/1745691614551642. Quantifies the Type M (exaggeration) ratio and Type S (sign) error conditional on threshold crossing under noise.
- Berk, R., Brown, L., Buja, A., Zhang, K. & Zhao, L. (2013). *Valid post-selection inference*. Annals of Statistics 41(2):802–837. https://doi.org/10.1214/12-AOS1077. Formalises valid statistical inference (PoSI) when the tested hypothesis itself was selected by searching the same data.
- Zöllner, S. & Pritchard, J. K. (2007). *Overcoming the winner's curse: Estimating penetrance parameters from case-control data*. American Journal of Human Genetics 80(4):605–615. https://doi.org/10.1086/512821. Quantifies and corrects threshold-conditioned effect inflation in genomics.

Lampinen et al. and Eisape et al. above provide direct empirical evidence of some human-like reasoning patterns in language models, while showing that model and human errors are not identical. The proposed FN/FP layering, actual optimal thresholds, and causal explanation of shared reasoning errors need independent experimental evaluation.

