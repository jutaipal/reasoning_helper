# F45 verification

[Principle and independent Lean statements](proofs/MATH_REFERENCE.md#f45) · [H-ASA](https://github.com/jutaipal/self-abstracting-networks/blob/8f2c96e7354e1299323bd23cead54ade2191e2e8/docs/F45_TASK_CHECKS.md) · [urH-ASA study](https://github.com/jutaipal/self-abstracting-networks/tree/6a6d596985aac0b9bbbdecb8a67ad63689bfdab4/benchmarks/urhasa/voice/multisinger/f45)

**When can a summary stand in for the original?** Exactly when it retains every distinction required by the task, assuming a deterministic decoder with access only to that summary and a default for unused codes. A single bit may suffice for one task. A 70-dimensional point can fail another.

For fixed observations, representations and decisions, a missed distinction has three possible first points of exact equality. If the observations already coincide, collect different evidence. If the map merges the observations, revise the representation. If only the decision coincides, change the readout or investigate the tolerance. A new decision cannot recover an exact collision from the same representation alone. Harmless changes should survive the acceptance test. Use short edits, reorderings and whole changes. A passed finite suite only covers the declared contrasts.

## Verification on 1 January 2027

Lean 4.16.0 (128a1e6b0a82). All seven new results checked directly, with no placeholder axioms. The existing scalar file names Lean 4.37.1 and does not compile directly on 4.16.0 because of a missing lemma name. A temporary prelude proves that library lemma by definitional equality. All three old theorems then passed without changing the file. Axioms across both checks are limited to propext, Classical.choice and Quot.sound. No mathematical result here claims to identify which sound matters or to validate the exchangeability of a dataset.

```bash
nohup lean proofs/FailureModes_F45_TaskSufficiency.lean > f45-task.log 2>&1
# For the older compiler, test the existing scalar source with this prelude.
nohup bash -ec '
  tmp=$(mktemp -d)
  trap "rm -f \"$tmp/scalar.lean\" && rmdir \"$tmp\"" EXIT
  { echo "theorem Fin.val_castSucc {n : Nat} (i : Fin n) : i.castSucc.val = i.val := rfl"
    cat proofs/FailureModes_F45_ScalarSummaryCompression.lean
  } > "$tmp/scalar.lean"
  lean "$tmp/scalar.lean"
' > f45-scalar.log 2>&1
```

The music evaluation was a retrospective test. The system learned the first eighth of the recording without phoneme labels, but the stability of the cutoff differed by donor. Exact waveform recovery, preservation of an observed local cue and recognition of the intended phoneme are separate claims.
