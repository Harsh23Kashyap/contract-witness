# Contract Witness — prospective protocol v1

Saved before scorer implementation or examination of evaluation outcomes. A bounded companion to Endres et al., FSE2024, DOI10.1145/3660791, Fig1 and Section2.1. The paper's Fig1 check is expressly a partial postcondition, not a complete specification. Its limitations already discuss tests and mutants; no new discovery or paper-error claim.

## Domain and cohort

Input and candidate output lists use alphabet[0,1,2], lengths0..4, shortlex order. Each domain has121lists. Exhaustive14641input/output pairs:121reference outputs and14520incorrect outputs. Exact reference removes every occurrence of values whose input count exceeds1, preserving order. Reference outputs fit this output domain. No randomness or seed. Full fixed census, no adaptive stopping or tuning. No LLM, GPU, corpus, upstream harness or generated-source execution.

Three obligations, bit1/2/4:
1. eligibility: every output element has input multiplicity exactly1. This independently implements the paper's Fig1 second predicate; empty output passes vacuously.
2. coverage: every input value with multiplicity1 is included in the output (set inclusion, not an equality oracle).
4. order: output is a subsequence of input, with positional multiplicity respected.

Evaluate all8conjunctions, including mask0(True), mask1(source partial), mask7(extension). Also negative control nonempty-patch=eligibility AND len(output)>0; source Fig1 incorrect set-count condition len(set(input))==len(set(output)); and strong simple reference-oracle output==reference. Total11contracts,161051pair/contract Boolean decisions. Source predicate is original mathematical/algorithmic reimplementation, not artifact program execution. Python types/exceptions are outside the declared lists-of-integers domain.

Ten fixed deterministic perturbation functions: empty returns[]; identity input; stable-unique first occurrence of every value; sorted-unique sorted input set; repeated-only keeps all occurrences with inputcount>1; drop-first/drop-last remove the first/last reference element; reverse-reference reverses correct output; sort-reference sorts correct output; double-reference-clipped repeats reference twice then slices to4. Stable-unique corresponds in behavior to pinned source response0 for task26; all implementations here independently written. Others are authored controls. Not natural-model bug distribution. Compute entire121-input output signature for each, verify each differs from reference and every other mutant; if any duplicates exist, retain all IDs but collapse exact signatures for the paper-style mutant score and report which. No removal based on measured contract efficacy.

## Baseline and substantive extension

Reproduce the selected partial predicate and Section2.1 test-set correctness/bug-completeness kernel on the bounded universe. A contract is bounded-reference-correct only if all121correct outputs pass. For such contracts only, mutant completeness is fraction of distinct incorrect mutant signatures rejected on at least one input. Invalid contracts have null completeness, not a misleading high score. Fraction arithmetic exact, decimal formatting secondary.

Extension conjoins coverage and order with eligibility and exposes missing obligations and concrete counterexamples. Compare all8combinations to identify the contribution of each. Full-reference equality is the strong control; True is the vacuous control. The nonempty-patch and incorrect source-set-count condition diagnose rejecting legitimate reference outputs. This is a compositional debugging/teaching tool, not a new synthesis model or a claim the source paper intended its partial check to be complete.

## Primary endpoints and raw record

For each11contracts save correct pairs accepted/rejected; incorrect pairs accepted/rejected (denominator14520); reference-correct status; mutant kill set and exact score when eligible. Main comparison source-mask1 versus extension-mask7, with explicit oracle control. Save minimal wrong accepted-output witness and minimal correct-output rejection for each contract using frozen shortlexinput then shortlexoutput order; do not cherry-pick witnesses. Also save every pair's11-bit truth vector, each mutant's121outputs and allkill-witness inputs. Report no sampling confidence intervals, user study, real-world bug prevalence or unbounded proof. If mask7fails either correctness or full bounded discrimination, report failure rather than changing obligations post-hoc.

## Independent checks, replay, failures

Independent checker computes reference using value-frequency positions, coverage via counts and set membership, and subsequence by enumerating all2^n positional subsequences, rather than runner's forward iterator. Check all161051truth decisions and summaries, minimal witnesses, every mutant signature, allkillwitnesses, conjunction monotonicity, source partial and oracle controls. Planted corruptions must reject a flipped truth bit, altered reference output, changed summary denominator and missing input row. Verify prospective seal. Same-environment byte-identical replay to separate path; fresh environment claim only with actual separate execution. Record timings/environment and preserve first failures. No amendment or evaluation yet at seal time.

Application working concept: Contract Witness, an inspectable input/output trace showing which obligations pass even when candidate output is wrong, why a patch rejects a legitimate empty output, and which composition fixes that witness. User changes saved lists/contracts, compares to reference, examines full census and exports labeled JSON/CSV. No arbitrary code execution or implied model generation. Desktop/phone/error/empty/invalid/recovery and actual exported files must be verified before publication. Public source assets/licenses reviewed; private contact/history kept out of repository.
