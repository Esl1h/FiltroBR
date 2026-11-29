# Cobertura

Ainda não houve um crawl completo, então não há métrica publicada. O relatório sai do workflow manual `crawl.yml`, que roda `tools/crawl/crawl.py` e `tools/crawl/coverage.py`, e aparece no resumo da execução e no artefato `coverage-report`. Ele só entra aqui depois de revisado.

## O que já foi medido

Um teste de fumaça local de 2026-11-29 usou 3 sites do bucket 1000 do CrUX (g1, ge e noticias.uol.com.br) nas 3 configurações: `none` (sem listas), `recommended` (AdGuard Spanish/Portuguese, EasyList e EasyPrivacy) e `filtrobr` (as recomendadas mais o FiltroBR). O UOL respondeu 403 ao user agent do projeto e ficou de fora; sobraram 6 páginas, todas da Globo. Por isso os números abaixo mostram que o pipeline funciona, não a cobertura do Brasil.

- Requisições a anúncios conhecidos por página, em média: 66,0 sem listas, 2,7 com as recomendadas e 2,7 com o FiltroBR.
- O FiltroBR não mudou o resultado de rede, porque `src/network` está vazio. Nenhum seletor dele encontrou elemento visível nessas páginas.

A definição de "anúncio conhecido" e o que o motor não aplica estão em `tools/crawl/coverage.py` e em `docs/OPEN-QUESTIONS.md`.
