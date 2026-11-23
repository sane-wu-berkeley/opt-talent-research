# Paying before the Job Offer

[Read the compiled manuscript](main.pdf). The LaTeX source includes seven sections, the proofs, a computational appendix, and the bibliography. The vector figures and generated table rows are included so that the paper can be compiled independently of the underlying microdata.

## Compile the manuscript

From this directory, run:

```sh
tectonic main.tex
```

Tectonic resolves the bibliography and cross-references. The output is `main.pdf`.

## Reproduce the exhibits

After completing the repository’s empirical and calibration stages, run the following commands from the repository root in the project’s Python environment:

```sh
python paper/build_exhibits.py
cd paper
tectonic main.tex
```

The exhibit script uses the Stage 6 model and wage draws, the institution-level award panel and financial inputs, and the verified historical and production tables. It computes national market shares across fixed financial-capacity quartiles, solves the welfare comparison at two work horizons, and finds revenue-matched rates for a named employer posting escrow before recommendation. The remaining numeric exhibits transcribe the historical and production tables. All currency amounts in simulations use 2024 U.S. dollars. The empirical data stay in the project’s local data directory.
