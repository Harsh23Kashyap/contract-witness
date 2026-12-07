# Contract Witness

An exact, interactive companion to a partial duplicate-removal postcondition in Endres et al. (FSE 2024). Edit a bounded input/output pair, compose obligations, inspect what a pass still permits and export its witness. The app reads saved results; it does not generate code or run a language model.

[Application](https://harsh23kashyap.github.io/contract-witness/) · [Paper](https://doi.org/10.1145/3660791) · [Findings](FINDINGS.md) · [Sealed protocol](study/PROTOCOL.md) · [Quality scope](QUALITY.md)

The authored list census has 14,641 pairs and 11 contracts. The valid partial predicate admits 2,160 wrong pairs; eligibility plus coverage plus order matches the explicit reference oracle throughout this bounded domain. A nonempty patch rejects 28 legitimate outputs. These counts are not the paper's experimental results or a natural bug distribution. The paper already treats the predicate as partial.

## Reproduce

Python 3.12+ standard library only:

```sh
python3 code/run.py
python3 code/check.py
python3 build.py
python3 -m http.server 8000 --directory website
```

Open localhost:8000. The runner verifies the prospective input/protocol seal. The independent checker verifies every pair decision and rejects four planted corruptions. Original local environment is in analysis/environment.json; replay.json records same-environment byte identity. CI checks the saved data separately in Python 3.12.

Code, authored inputs, complete truth masks and mutant outputs are included. Source PDFs, acquired generated programs, private correspondence and credentials are excluded. This independent companion has no affiliation or endorsement by the paper's authors or UMass Amherst. No novelty, model-quality or full benchmark-reproduction claim.
