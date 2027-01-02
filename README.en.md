# Asymptora: methods

[Versão em português](README.md)

Five Jupyter notebooks that recompute, in separate code, the figures shown on the panels of
[www.asymptora.com](https://www.asymptora.com/en/), from the open series in
[asymptora/dados](https://github.com/asymptora/dados/blob/main/README.en.md). Each one starts from a question, shows
the calculation, compares the result with the website and tests how far the conclusion depends on the choices made.

By [Higor Cazuza](https://orcid.org/0009-0003-0728-8764) and
[Janaína Cazuza](https://orcid.org/0009-0003-3695-8237). The notebooks are in Portuguese. Formulas, code, figures and
tables can be followed with the [column guide](https://github.com/asymptora/dados/blob/main/README.en.md#reading-the-columns)
and the [bilingual glossary](https://github.com/asymptora/dados/tree/main/referencias/glossario).

## Why recompute our own numbers

An automated test shows that a program does what its author intended. It does not show whether the author understood
the source or wrote the right formula. So each calculation is done twice, in separate code: once in `asymptora/dados`,
which feeds the website, and once here, rewritten from the series. If they disagree, at least one is wrong, and the
automation stops.

The second reason is choice. Almost every figure depends on a window, a weight or a field of the source. The
sensitivity section of each notebook changes these choices one at a time and says what holds and what does not.

## What each notebook answers

| Notebook | Question | What holds | What does not |
|---|---|---|---|
| [Prices](notebooks/preco.ipynb) | How was the spot price (PLD) formed, and what price did wind and solar capture in the Northeast? | Solar captured less than the average price over the 12 months of 2026 | The advantage of wind, 2.4% over 30 days, changes sign in longer windows |
| [Hydrology](notebooks/hidrologia.ipynb) | Is reservoir storage unusual for the time of year? | It is far above the median, with every reference tested | "The highest for the date" holds for 10 or 15 years, and not for 20 or 26 |
| [Operation and grid](notebooks/operacao-e-rede.ipynb) | How much flexibility did the system need, and what limited wind and solar generation? | Curtailment came mostly from surplus energy, by the ONS classification | The ranking of submarkets by curtailment ratio changes with the window |
| [Distribution](notebooks/distribuicao.ipynb) | Is the quality of supply within the regulatory limit? | The national average is within it, and 23.0% of consumers were in areas that exceeded it in 2025 | The position of each state depends on the period |
| [One day in the system](notebooks/sin-no-dia.ipynb) | What happened on 29 December 2026, and how unusual was it? | The price at the floor in all 24 hours, and storage far above the median | The rank of that day's curtailment, which the source is still revising |

These are the results of version 1.1, with the data of 30 December 2026. Higor Cazuza wrote Prices and Hydrology,
Janaína Cazuza wrote Operation and grid and Distribution, and both are responsible for One day in the system. The work is
descriptive and exploratory: no hypothesis was registered before seeing the data, and no notebook claims causality.

## Run it

GitHub shows the notebooks with their saved results, so nothing needs to be installed to read them. To run everything
from scratch, you need Python 3.12 and git:

```bash
git clone https://github.com/asymptora/metodos.git
cd metodos
python3.12 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
python executar.py
```

It takes a few minutes, with no GPU and no registration. Each notebook names the exact commit of the data it uses, the
libraries are pinned by version and hash, and the seeds are written in the notebooks. The automation runs all of it
again on every change and every Monday, and compares the figures with the website every day.

The tests check the calculation, and not the choice of method. An error in the source that our collection did not flag
would pass both calculations.

## Preregistration

A hypothesis test is only confirmatory when the question, the data and the rule were written down first. Each
registration is deposited on Zenodo before the first observation, with the code, and does not change afterwards.

| Registration | Question | Author |
|---|---|---|
| [Revision of curtailment data](registros/revisao-dos-cortes.md) (in Portuguese) | Does the first release of curtailment underestimate the consolidated value? | Janaína Cazuza |

## Internal check

No notebook is published before the other author runs it on their own machine and reviews the calculation and the text.
This is an internal check, and not peer review. The record of each check is in the
[Portuguese README](README.md#conferência-pelo-outro-autor).

## Cite

> CAZUZA, Higor; CAZUZA, Janaína. *Asymptora: métodos. Notebooks que refazem os números dos painéis do setor elétrico
> brasileiro*. Zenodo. https://doi.org/10.5281/zenodo.25853426

This DOI always leads to the latest version, and each version has its own. Cite the version you used.

## Licenses

The code is under the MIT license. Text and figures are under CC BY 4.0. ONS and CCEE data keep the Creative Commons
Attribution license of the source. ANEEL data, and the series derived from them, are under the Open Database License
(ODbL) 1.0.

## Questions and errors

Questions in English are welcome in the [issues](https://github.com/asymptora/metodos/issues) or at
contact@asymptora.com. If you found an error, tell us the notebook, the section and the value you expected.
