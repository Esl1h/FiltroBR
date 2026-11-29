# Dados

Entradas do crawler e da métrica de cobertura. Tudo aqui é gerado por `tools/coverage/top_sites.py`, exceto `br-brands.txt`, que é mantido à mão.

- `top-sites-br.csv`: origens `.br` e marcas brasileiras do ranking público do CrUX, até o bucket 50000. Colunas: `origin`, `rank_bucket` (1000, 5000, 10000, 50000, 100000, 500000 ou 1000000) e `categoria`. O ranking é global: o Brasil é aproximado pelo TLD `.br` e por `br-brands.txt`, porque a lista por país exige credencial do BigQuery. A categoria vem de palavras no domínio e fica `outros` quando nada casa; é uma heurística, não uma classificação.
- `br-brands.txt`: sites brasileiros em domínios que não terminam em `.br`.
- `protected-suggestions.txt`: bancos e domínios do governo vistos no ranking que o `protected-domains.txt` ainda não cobre. É só sugestão: entram em `src/allowlist/protected-domains.txt` por pull request revisado, nunca de forma automática.

## Origem e licença

A fonte é o cache público do CrUX em https://github.com/zakird/crux-top-lists (`data/global/current.csv.gz`), atualizado todo mês. Esse repositório não declara licença e a página oficial do CrUX no BigQuery também não. A página do Tranco descreve o CrUX como CC BY-SA 4.0, mas isso não foi confirmado numa fonte do Google. Até confirmar, trate estes arquivos como derivados de dados do Chrome UX Report sob CC BY-SA 4.0, com atribuição, e não como CC0 como as regras (veja `docs/OPEN-QUESTIONS.md`).
