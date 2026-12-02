# Research link check

Generated 2026-12-03 by fetching every research URL cited in the [README research section](../README.md#research-foundations-the-papers-behind-ensemblelp). Facts only; no source result is endorsed here. Register of record: [RESEARCH-FOUNDATIONS.md](RESEARCH-FOUNDATIONS.md).

## Method

- **arXiv:** `GET https://arxiv.org/abs/<id>`; title, authors and year read from the page `citation_*` metadata and compared with the title recorded in the repo registers ([`research/research-tradfi/citations.json`](../research/research-tradfi/citations.json), [`research/citations.json`](../research/citations.json)).
- **DOI:** first hop of `https://doi.org/<doi>` without following redirects (302 means the DOI resolves), then a normal fetch of the publisher page, then the Crossref record (`api.crossref.org/works/<doi>`) for title, authors and year. Several publishers (Taylor and Francis, Springer Nature, INFORMS, Wiley) answer scripted requests with 403; those rows are marked and rely on the Crossref registry record for identity.
- **Whitepapers, standards, docs:** `GET` the URL; for PDFs the first page text was extracted with `pdftotext`; for HTML the `<title>` was read.
- DOI links in the README percent-encode `(`, `)`, `<`, `>` and `;`; the encoded form was also fetched and resolves (302 to the publisher).
- A "title match" compares the normalized (case, punctuation, whitespace) recorded title with the observed title.

## arXiv papers

| arXiv ID | URL | HTTP | Observed title | Authors (arXiv) | Year | Title match |
|---|---|---:|---|---|---:|:---:|
| 2609.37963 | <https://arxiv.org/abs/2609.37963> | 200 | Not All LPs Are Equal: The Active-Passive Gap in Automated Market Maker Liquidity Provision | Sadeghi, Agathe; Liu, Dingyue; Moallemi, Ciamac; Wan, Xin; Zhu, Brian | 2026 | yes |
| 2208.06046 | <https://arxiv.org/abs/2208.06046> | 200 | Automated Market Making and Loss-Versus-Rebalancing | Milionis, Jason; Moallemi, Ciamac C.; Roughgarden, Tim; Zhang, Anthony Lee | 2022 | yes |
| 2306.09421 | <https://arxiv.org/abs/2306.09421> | 200 | FLAIR: A Metric for Liquidity Provider Competitiveness in Automated Market Makers | Milionis, Jason; Wan, Xin; Adams, Austin | 2023 | yes |
| 2106.12033 | <https://arxiv.org/abs/2106.12033> | 200 | Strategic Liquidity Provision in Uniswap v3 | Fan, Zhou; Marmolejo-Cossío, Francisco; Moroz, Daniel J.; Neuder, Michael; Rao, Rithvik; Parkes, David C. | 2021 | yes |
| 2610.28863 | <https://arxiv.org/abs/2610.28863> | 200 | A game-theoretic analysis of the market microstructure in decentralized exchanges with concentrated liquidity | Belokon, Mikhail; Berezovskiy, Rostislav | 2026 | yes |
| 2607.06166 | <https://arxiv.org/abs/2607.06166> | 200 | When do prophets profit in prediction markets? | Gu, Anri; Kagan, Nicole; Sun, Alec; Wu, Jibang; Xu, Haifeng | 2026 | yes |
| 1204.0305 | <https://arxiv.org/abs/1204.0305> | 200 | Shadow prices and well-posedness in the problem of optimal investment and consumption with transaction costs | Choi, Jin Hyuk; Sirbu, Mihai; Zitkovic, Gordan | 2012 | yes |

## DOI-identified papers

| DOI | `doi.org` first hop | Publisher page | Crossref | Crossref title | Year | Title match |
|---|---:|---:|---:|---|---:|:---:|
| [`10.1198/016214506000001437`](https://doi.org/10.1198/016214506000001437) | 302 | 403 (publisher blocks scripted GET) | 200 | Strictly Proper Scoring Rules, Prediction, and Estimation | 2007 | yes |
| [`10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2`](https://doi.org/10.1175/1520-0493%281950%29078%3C0001:VOFEIT%3E2.0.CO%3B2) | 302 | 200 | 200 | VERIFICATION OF FORECASTS EXPRESSED IN TERMS OF PROBABILITY | 1950 | yes |
| [`10.1057/jors.1969.103`](https://doi.org/10.1057/jors.1969.103) | 302 | 403 (publisher blocks scripted GET) | 200 | The Combination of Forecasts | 1969 | yes |
| [`10.1006/jcss.1997.1504`](https://doi.org/10.1006/jcss.1997.1504) | 302 | 200 | 200 | A Decision-Theoretic Generalization of On-Line Learning and an Application to Boosting | 1997 | yes |
| [`10.1006/inco.1994.1009`](https://doi.org/10.1006/inco.1994.1009) | 302 | 200 | 200 | The Weighted Majority Algorithm | 1994 | yes |
| [`10.1016/0169-2070(89)90012-5`](https://doi.org/10.1016/0169-2070%2889%2990012-5) | 302 | 200 | 200 | Combining forecasts: A review and annotated bibliography | 1989 | yes |
| [`10.1016/j.ijforecast.2024.11.006`](https://doi.org/10.1016/j.ijforecast.2024.11.006) | 302 | 200 | 200 | Decision-focused linear pooling for probabilistic forecast combination | 2025 | yes |
| [`10.1080/01621459.1997.10473615`](https://doi.org/10.1080/01621459.1997.10473615) | 302 | 403 (publisher blocks scripted GET) | 200 | Bayesian Model Averaging for Linear Regression Models | 1997 | yes |
| [`10.1080/14697680701381228`](https://doi.org/10.1080/14697680701381228) | 302 | 403 (publisher blocks scripted GET) | 200 | High-frequency trading in a limit order book | 2008 | yes |
| [`10.1287/moor.15.4.676`](https://doi.org/10.1287/moor.15.4.676) | 302 | 403 (publisher blocks scripted GET) | 200 | Portfolio Selection with Transaction Costs | 1990 | yes |
| [`10.1111/j.1540-6261.1952.tb01525.x`](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x) | 302 | 403 (publisher blocks scripted GET) | 200 | PORTFOLIO SELECTION* | 1952 | yes |
| [`10.21314/jor.2000.038`](https://doi.org/10.21314/jor.2000.038) | 302 | 200 | 200 | Optimization of conditional value-at-risk | 2000 | yes |

Crossref authors for each DOI:

- `10.1198/016214506000001437`: Tilmann Gneiting; Adrian E Raftery
- `10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2`: GLENN W. BRIER
- `10.1057/jors.1969.103`: J. M. Bates; C. W. J. Granger
- `10.1006/jcss.1997.1504`: Yoav Freund; Robert E Schapire
- `10.1006/inco.1994.1009`: N. Littlestone; M.K. Warmuth
- `10.1016/0169-2070(89)90012-5`: Robert T. Clemen
- `10.1016/j.ijforecast.2024.11.006`: Akylas Stratigakos; Salvador Pineda; Juan Miguel Morales
- `10.1080/01621459.1997.10473615`: Adrian E. Raftery; David Madigan; Jennifer A. Hoeting
- `10.1080/14697680701381228`: Marco Avellaneda; Sasha Stoikov
- `10.1287/moor.15.4.676`: M. H. A. Davis; A. R. Norman
- `10.1111/j.1540-6261.1952.tb01525.x`: Harry Markowitz
- `10.21314/jor.2000.038`: R. Tyrrell Rockafellar; Stanislav Uryasev

## Whitepapers, standards and documentation

| Source | URL | HTTP | Observed identity | Match |
|---|---|---:|---|:---:|
| Uniswap v3 Core (whitepaper) | <https://app.uniswap.org/whitepaper-v3.pdf> | 200 | Uniswap v3 Core / March 2021 / Hayden Adams | yes |
| Uniswap v4 Core (whitepaper) | <https://app.uniswap.org/whitepaper-v4.pdf> | 200 | Uniswap v4 Core / August 2024 / Hayden Adams | yes |
| GIPS Standards Handbook, 3rd edition | <https://www.gipsstandards.org/wp-content/uploads/2021/03/gips-handbook-3rd-edition.pdf> | 200 | GLOBAL / INVESTMENT / PERFORMANCE ® | yes |
| ESMA Guidelines on performance fees | <https://www.esma.europa.eu/sites/default/files/library/esma34-39-992_guidelines_on_performance_fees_en.pdf> | 200 | Guidelines / On performance fees in UCITS and certain types of AIFs / 05/11/2020 | ESMA34-39-992 EN | yes |
| ERC-4626 canonical text (pinned) | <https://github.com/ethereum/ERCs/blob/10eca3cea34986aeeac0af98ad061ab8928dc15d/ERCS/erc-4626.md> | 200 | ERCs/ERCS/erc-4626.md at 10eca3cea34986aeeac0af98ad061ab8928dc15d · ethereum/ERCs · GitHub | yes |
| Uniswap v4 Hooks docs | <https://developers.uniswap.org/docs/protocols/v4/concepts/hooks> | 200 | Uniswap v4 Hooks | Uniswap Developers | yes |
| Uniswap v4 Flash Accounting docs | <https://developers.uniswap.org/docs/protocols/v4/concepts/flash-accounting> | 200 | Uniswap v4 Flash Accounting | Uniswap Developers | yes |

## Summary

- 26 URLs checked; 26 resolve and match their recorded identity.
- 6 DOIs return 403 from the publisher page to scripted requests but resolve at `doi.org` (302) and match the Crossref record: `10.1198/016214506000001437`, `10.1057/jors.1969.103`, `10.1080/01621459.1997.10473615`, `10.1080/14697680701381228`, `10.1287/moor.15.4.676`, `10.1111/j.1540-6261.1952.tb01525.x`.
- Not on arXiv (primary source linked instead): Uniswap v3 and v4 whitepapers, GIPS Handbook, ESMA guidelines, ERC-4626 text, and all DOI-identified papers.
- Unverified and omitted: none.
