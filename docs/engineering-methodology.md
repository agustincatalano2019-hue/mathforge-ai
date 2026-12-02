# Engineering methodology

## Objective
Provide deterministic, auditable supervision signals for mathematical AI answer evaluation without trusting a second probabilistic language model as judge.

## Mathematical families
The generator samples bounded integer parameters to construct 12 problem families: rational addition, linear equations, quadratic integer roots, conditional probability, combinations, determinants, modular exponentiation, polynomial derivatives, linear systems, arithmetic series, greatest common divisors, and definite polynomial integrals.

For linear equations, a solution x is sampled first; c=ax+b. The independent solver computes x=(c-b)/a. For quadratics, roots r,s define x²-(r+s)x+rs=0; the solver computes the discriminant and roots. For systems, a nonsingular matrix A and sampled vector x define b=Ax; elimination reconstructs the solution. Modular exponentiation uses repeated squaring rather than the generator's built-in pow. GCD uses Euclid's algorithm. The combinatorial baseline uses a multiplicative recurrence; the generator uses math.comb.

Some generator and solver formulas necessarily overlap; these are internal consistency checks rather than independent numerical validation in every family.

## Exactness and representations
Use Fraction for rational arithmetic to avoid floating-point equality artifacts. The AST visitor accepts integer literals, unary signs, addition, subtraction, multiplication, division and bounded integer exponentiation. Bounds: 256 input characters, 80 AST nodes, 512-bit rational components, exponents of magnitude at most 16, sequence length at most 32. No eval, dynamic imports, attribute access or execution of submitted text.

Canonical scalar equality compares reduced rationals. Vector equality preserves coordinate order. Set equality ignores root order and duplicates. Polynomial coefficients are ascending; trailing zeroes are removed.

## Experimental design
Each family receives 200 generated problems with seed 42. Each policy is scored on the identical problem. Accuracy is macro-averaged across families; because counts are balanced, it equals micro accuracy for the full benchmark. Held-out accuracy is micro-averaged. The exact solver is a reference algorithm, not a learned policy. The rounded policy intentionally rounds scalar fractional answers to two decimal places, while the heuristic uses explicit misconception rules. Do not interpret the comparison as model superiority.

Content fingerprints derive from family and canonical JSON parameters. An 80/20 hash-based partition keeps identical parameterizations in the same partition; realized counts vary. The split does not guarantee semantic or template independence. Preference data is produced only from the train partition, suppressing duplicate fingerprints and only accepting pairs whose chosen answer passes and rejected answer fails. Distinct parameterizations may yield equivalent prompts or answers.

## External evaluation protocol
Provide only held-out IDs and prompts to the model; keep gold answers private. Request a raw answer string or array of strings as specified by the problem. Map responses to IDs, treating extraction failures as missing or invalid. Evaluate once on locked held-out data. Report coverage, exact match, invalid format and mathematical mismatch separately. Never tune on the held-out set. A future benchmark should segregate templates and incorporate independently sourced problems.

## Audit and testing
Metamorphic checks transform equivalent rational values (multiply numerator and denominator by 7), reverse unordered solutions, append polynomial zeros or add vector components to zero. Invalid AST syntax and resource-intensive expressions must produce invalid_format, not just a nonmatching answer. Regression tests cover equivalence, precedence, powers, vector order, invalid expressions, data split leakage, preference validity, and independent seed generation.

## AI training application
The chosen/rejected format can seed a downstream preference-optimization experiment. Before using it, define the tokenizer and response schema, verify provenance and deduplication, balance error categories, and check for reward hacking. Train/validation/test sets should be separated by template and source. No training has been performed here.

## Interview defense
1. Why exact rationals rather than float comparison? Explain false accept/reject tradeoffs.
2. Why not use Python eval? Discuss untrusted input, AST allowlists and resource limits.
3. Why distinguish a vector from a set? Coordinates are ordered, roots may not be.
4. How could a model game the verifier? Answers may be correct with invalid reasoning; evaluate explanation quality independently.
5. Why is 100% not a generalization result? Solver has structured parameters and known templates.
6. How would you scale? Stream generated rows, version datasets, parallelize independent cases, record model inference cost, add template-level holdouts and statistical uncertainty.
