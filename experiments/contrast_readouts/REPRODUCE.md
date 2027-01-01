# Reproduce the contrast checks

Run from this directory on the research branch. Dependencies used here
were Python 3.12, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, openpyxl 3.1.5,
GCC and Lean 4.16.0 with Std. No optimisation, external model API or GPU.
Set AUTOSEED to a checkout containing the pinned parent, INPUTS to its
data cache and ANNOTATIONS to the three external tables. The commands
below show the fresh-directory equivalent. All code paths verify pinned
source hashes. This experiment adds a case study and a proof file, with
links from the README and checklist. Existing programs are unchanged.

```bash
set -eo pipefail
work=$(mktemp -d)
export AUTOSEED="$work/autoseed_graph" INPUTS="$work/inputs"
export ANNOTATIONS="$work/annotations" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$INPUTS" "$ANNOTATIONS" "$work/out"
nohup git init -q "$AUTOSEED"
nohup git -C "$AUTOSEED" remote add origin https://github.com/jutaipal/autoseed_graph.git
nohup git -C "$AUTOSEED" fetch --depth=1 origin 04ed5b538d9278dfe35d26936811d35cdc10b024
nohup git -C "$AUTOSEED" checkout --detach FETCH_HEAD
for c in matched allpaths sensitivity
do
  nohup gcc -std=c11 -O3 -Wall -Wextra -Werror -shared -fPIC "$c.c" -o "$c.so"
done
for name in match trace routes removal allpaths sensitivity attention falsify inside verify
do
  nohup python -u "$name.py" "$work/out" > "$work/$name.log" 2>&1
done
nohup lean ../../proofs/ContrastReadouts.lean
```

Only the last three model experiments require Pythia. They reuse the
parent loader, which verifies a roughly 220 MB model and baseline cache.
Its HTTP range requests require a host serving the specified byte ranges.
Prepopulating INPUTS with the verified files avoids all downloads. Exact
model margins may vary with NumPy and BLAS. The main analysis uses
float32 on released model weights. We also repeated the invariant assay
in float64. No independent model engine was used.

## Audit trail

* [dataset.py](dataset.py) pins the three annotation URLs, parent data
  checksums and unique-name joins. The parent supplies the original
  connectivity, checkpoint and tokenizer hashes. The original selection
  used seed 76101, with a matrix index. We independently re-evaluated
  eligibility and matched every saved block flag. Coordinates use original
  zero-based sample indices. Each animal trace has one row per qualifying
  pair and a list of every external common target in original node IDs.
  Each target record gives ID, contacts from p and q, their two signs,
  third-arm contacts and total direct contacts from the input triad.
  Sign zero denotes unresolved. The bit order is the JSON order field,
  low bit first. The hits tables contain one row per primary signed
  candidate target. Confidence values are presynaptic annotations.
* [match.py](match.py) and [matched.c](matched.c) save every null count,
  acceptance and movement diagnostic. Seeds 78101 and 78102 (worm and
  fly) produce the respective intermediate graphs. Draw j uses
  10000 × seed + j, with an extra 5000 for within-row permutations.
  Edge randomisation uses SplitMix64 and rejection sampling. Network
  integrity checks run on the intermediate state, the first two and last
  draws. [trace.py](trace.py) re-evaluates all observed C results using
  explicit eight-state tests in Python. The two auxiliary scorers reuse
  the same draws, verifying their mobility and acceptance traces.
* [routes.py](routes.py) and [removal.py](removal.py) enumerate every
  two-edge route from the selected inputs to each primary hit. Unknown
  products are allowed to vary independently between negative and
  positive contact products. This overbounds uncertainty when signs are
  shared. The worst margin equals the smallest oriented single response
  or any lower pair minus the upper singleton on the complementary input.
  Check all eight interval corners independently. The stricter confidence
  control here changes only the final-hop sign labels.
* [attention.py](attention.py) reuses the original uppercase trial IDs
  and generates fresh lowercase lists (78352). [falsify.py](falsify.py)
  changes one token in the same prompts, then uses seed 78353 with new
  pairs and suffix conditions. Files fresh.json and falsify.json contain
  the option logits. [inside.py](inside.py) records branch contributions
  and checks final-logit reconstruction. The projection file contains
  raw row-aligned values in the order given by projection.json.
* [verify.py](verify.py) checks positive and negative toy examples,
  synthetic contrast identities, parent cohort, every saved permutation
  tail and mean, isolated examples via explicit enumeration, and prompt
  and residual results. All checks and the Lean compilation passed.
  [DESIGN.md](DESIGN.md) distinguishes the initial plan from subsequent
  sensitivity checks and includes the questions verbatim.

## Open questions

| Goal | Where this stopped | Clue | Likely unlock | Smallest discriminating experiment |
|---|---|---|---|---|
| Demonstrate subtraction | The sign proxies omit receptors, gain and timing | Two isolated pairs share MBE18 R | Independent physiological signs and gains | Stimulate all eight states, remove each arm and measure the gap |
| Identify a comparison operator | The four-query result fails on the inverse question | Direction-sensitive signal is small despite a frequency signal | Controlled intervention on residual terms | Swap instruction-specific states with decoys under a fresh wording |
| Transfer beyond a small model | Only Pythia-70M and one forced-choice prompt were examined | Results weaken at near ties | Test other checkpoints and tasks | Pre-register disjoint symbols, model families, lengths and free generation |
