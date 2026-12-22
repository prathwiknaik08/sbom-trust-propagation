# Dependency depth and software trust scores

How much does a dependency's position in a graph affect its influence on a package score? This study isolates two functions from [Mimecast SBOM-Graph](https://github.com/mimecast/sbom-graph) and compares the original scoring rule with a modified one.

Changing the decay weight from 0.2 to 0.8 left all original scores unchanged. In the modified model, the effect on the 1,000 lowest-trust packages depended on which nodes were eligible.

| Candidate pool | Mean membership turnover on five 100K-node graphs |
| --- | ---: |
| All packages | 0.68% |
| Packages with dependencies | 33.74% |

These synthetic tests quantify sensitivity. They do not establish better risk predictions.

## Reproduce

```sh
python3 -m unittest -v test_invariant
python3 study.py
python3 verify.py
```

## Methods and limitations


Run python3 study.py from this directory (Python 3.9+, standard library).
This regenerates results.csv. reference.csv is the original run on Python 3.9.6.
upstream.py includes the two unmodified functions from Mimecast's sbom-graph
sbom-graph-enrichment/src/sbom_graph_enrichment/tasks.py lines 628–755.
Source file SHA256 ccfaa8816dbd085f9f0f570ad520e052c560696de4db1d0fc6c99deb6f0195a6.
See LICENSE. No Celery or DB execution. No change made to the upstream project.

The eight equal layers have edges to three sampled nodes in the preceding
layer per non-leaf. Direct trust scores are uniform on [0,10], rounded to
two decimals. All nodes are scored. Lower trust means higher risk.
The separate weakest-link metric is not used. Synthetic results measure
sensitivity, not predictive quality, accuracy or real-world impact.

The baseline normalizes a common positive weight, so it cancels in exact
arithmetic. Recursion still multiplies influence by (1-alpha) per hop on
a chain, before rounding. Alternative: for parent v use
E(v) = alpha*d(v) + (1-alpha)*mean((1-delta)*d(c)+delta*E(c))
over children c. Leaves keep d. Thus a child's direct trust retains the
weight removed from its descendants. Delta=1 recovers the original model
in exact arithmetic; delta=0 stops after immediate children. This is one
possible model, not an accepted patch. Both round non-leaf scores to cents.

CSV: alpha=0.4. upstream_delta_changes and alt_delta_changes count changes
from delta=.2 to .8 within each method. changed_at_08 compares the methods
at .8. k is 1% of total nodes in both populations. all_replaced and
nonleaf_replaced count IDs leaving the highest-risk k between methods at
.8, for all nodes and for nodes with dependencies respectively.
nonleaf_alt_delta_replaced compares .2 and .8 within the alternative.
Ties break by ascending integer ID. Percent turnover = 100 * replaced / k.
The two populations should be reported together. Non-leaf analysis is
exploratory. At 100k nodes mean turnover across five seeds is 0% overall,
13.44% among non-leaves between models, and 33.74% among non-leaves
when varying delta in the alternative. No outcome labels were used.

## Constant-score regression and expanded ranking check
Run python3 -m unittest -v test_invariant before python3 study.py.
tests.txt records the original regression run for this version. The test
requires exact 10.0 at every node with alpha=0.4. It covers 1,001 delta
values on an irregular DAG and five on each of 15 generated DAGs.
For any delta in [0,1] the result also follows by induction: leaves have
score 10. Each child contributes (1-delta)*10 + delta*10 = 10.
Averaging and blending with the parent's 10 returns 10. This applies to
fully scored DAGs in child-first order. It does not validate cycles,
missing scores, real-world ranking quality or the upstream model at delta=0.

results.csv is the expanded rerun. Its first nine columns can be compared
against reference.csv. all_alt_delta_replaced counts top-k replacements
over all nodes when changing alternative delta from .2 to .8.
The last three columns count leaves among the overall top k for the
baseline at .8, alternative at .8 and alternative at .2, respectively.
Run python3 verify.py to check the original results and summarize turnover.

## Provenance

Experiment run on 22 December 2026. The experimental code, analysis and documentation were produced with AI assistance. Upstream authors retain credit for the original work.
