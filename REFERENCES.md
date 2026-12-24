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

Lampinen et al. and Eisape et al. above provide direct empirical evidence of some human-like reasoning patterns in language models, while showing that model and human errors are not identical. The proposed FN/FP layering, actual optimal thresholds, and causal explanation of shared reasoning errors need independent experimental evaluation.

## Fallacies, overstatement and misleading statements (added 2026-12-24)

DOIs checked. What was read, and how far, is marked where each paper is used.

- Fallacies as graded evidence: Hahn & Oaksford (2007), https://doi.org/10.1037/0033-295x.114.3.704. Used in [GRADED_RULES.md](theory/GRADED_RULES.md).
- Fallacy, spin and overstatement detectors: listed in the [fallacy detector README](fallacy_detector/README.md).
- Deception and misleading statements: McCornack (1992), Rogers et al. (2017), Shackel (2005), Frankfurt, Kerr (1998) and Greenberg (2009), listed in [WAYS_TO_MISLEAD.md](theory/WAYS_TO_MISLEAD.md).
