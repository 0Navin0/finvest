# Project workflow

Use the Conda environment named `codeastro` for all work in this repository.

## Safety and execution rules

- Perform all project root directory.
- Do not access files outside the project directory.
- Do not delete or overwrite a GitHub repository without the user's explicit
  permission.
- Do not run terminal, browser, or other commands without the user's explicit
  permission.
- Do not download or install software without the user's explicit permission.
- Before executing work, present the proposed plan and steps, then wait for the
  user's approval or suggested changes. Never execute a plan without consent.

After the user confirms that a feature implementation is settled, ask whether
they want the project documentation updated. If they agree, update `README.md`
and the conceptual derivation in `docs/` when relevant, in the same change or
immediately afterward. Document any changed assumptions, inputs, outputs,
formulae, and tests relevant to the feature.

## Documentation standards

For each implemented model or calculation, maintain two complementary forms of
documentation:

- Keep `README.md` concise and practical: explain what is calculated, state
  material assumptions and limitations in plain language, show representative
  usage, and give commands to run examples and tests.
- Keep a detailed conceptual derivation in LaTeX under `docs/`, and compile its
  PDF when the LaTeX changes. Begin with the real-world scenario and the target
  outputs. Define every variable and assumption, then derive each result in a
  logical, step-by-step mathematical sequence.
- Prefer symbolic variables and ratios to arbitrary normalized values. Show how
  unknown scales cancel in comparisons, so the derivation remains meaningful in
  human and financial terms. If an arbitrary index or normalization is used in
  code, explain its purpose and relation to the symbolic derivation.
- In every section and subsection, identify which values are known from the
  problem, supplied by the user, fixed by an assumption, and derived by the
  model. Explain why each derived formula is expressed in terms of its baseline
  inputs (for example, why projected P/E is written relative to known initial
  P/E).
- Simplify symbolic expressions algebraically whenever doing so makes the
  relationship clearer. State any substitution and sign convention introduced
  by the simplification, particularly when a formula uses a signed margin
  change. Keep that convention consistent with returned output fields.
- Distinguish scenarios that use different assumptions; do not silently apply
  a formula from one scenario to another. Document the implementation function,
  its inputs and outputs, validation boundaries, and the tests that verify the
  principal relationships.
