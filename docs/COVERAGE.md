# Cobertura

Relatório do workflow manual `crawl.yml`, que roda `tools/crawl/crawl.py` e `tools/crawl/coverage.py`, e aparece no resumo da execução e no artefato `coverage-report`.

## O que já foi medido

- **Crawl completo, 2026-12-01** (bucket 50.000, run 46734197750): 1.570 páginas medidas (348 falhas de carga). Sem requisições a anúncios conhecidos: 64,1% com o FiltroBR, 64,3% só com as recomendadas, 12,3% sem listas; 2,2 requisições a anúncios conhecidos por página nas duas primeiras, 53,3 sem listas. Ganho do FiltroBR sobre as recomendadas: 9 páginas, 34 elementos. O primeiro lote de `src/network` saiu dos hosts vazados (anúncios, trackers e popups de newsletter).
- Os "possíveis quebras" do relatório (120+ páginas de globo e lojas VTEX) não se confirmaram: FiltroBR não tem regra para esses domínios, injetou zero seletor a mais e os sites renderizam normais num navegador real (o Shopee, por exemplo, só direcionou a carga para captcha). Ficam como ruído do crawl, não como falso positivo das regras.
- **Fumaça local, 2026-11-29**: 3 sites do bucket 1000; provou o pipeline, números no histórico do git.

A definição de "anúncio conhecido" e o que o motor não aplica estão em `tools/crawl/coverage.py` e em `docs/OPEN-QUESTIONS.md`.
