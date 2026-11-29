# Como contribuir

O FiltroBR é uma lista de filtros para sites usados por brasileiros. Leia a [política de conteúdo](docs/POLICY.md) antes de propor uma regra: ela diz o que a lista bloqueia, o que nunca bloqueia e quando uma regra sai.

## Antes de abrir um pull request

- Se a regra com defeito vem de outra lista, reporte no projeto dela: a AdGuard Spanish/Portuguese está em [AdguardFilters](https://github.com/AdguardTeam/AdguardFilters/issues). Não copie regras dessa lista, que é GPLv3; escreva regras próprias.
- Anúncio não bloqueado, falso positivo, paywall e site novo: abra uma issue pelo formulário. Isso já traz o que precisamos para reproduzir.
- Regra de anúncio que as listas recomendadas já cobrem não entra. A checagem `tools/dedupe.py` avisa.

## Como escrever uma regra

- A sintaxe é a do uBlock Origin e precisa ser aceita pelo adblock-rust, o motor do Brave.
- Um arquivo por domínio registrável em `src/ads`, `src/annoyances` ou `src/paywall`, começando por `! === exemplo.com.br ===`. Regras de rede vão em `src/network`, exceções em `src/allowlist`.
- Regra nova leva, na linha anterior, um comentário de evidência: uma URL ou uma data `AAAA-MM-DD`.
- Regra frágil (só hash, `nth-of-type`) leva `! FRAGIL` na linha anterior.
- Não use regra genérica sem domínio, nem seletor que esconda navegação, rodapé, comentários ou barra lateral, nem `:style()` estético. Destravar rolagem ou altura de artigo é permitido.
- Não commite `dist/` nem `filters.txt`: o `build.yml` os gera depois do merge.

## Rodar as checagens na sua máquina

```
npm ci --prefix tools/adguard
scripts/build.sh
scripts/lint.sh main
cargo run --locked --release --manifest-path tools/compile_check/Cargo.toml -- dist/filtrobr.txt dist/filtrobr-ads.txt dist/filtrobr-annoyances.txt dist/filtrobr-paywall.txt
python3 tools/scriptlets_check.py
python3 tools/dedupe.py --base main
scripts/live-domains.sh main
```

Os testes ficam em `tests/`: `tests/*.sh` e `python3 -m unittest discover -s tests -p 'test_*.py'`. O teste de navegador do crawler só roda com o Playwright instalado (`pip install -r tools/requirements.txt && playwright install chromium`) e com `tests/engine_eval.sh` já executado; sem isso ele é pulado. O `compile_check` precisa do Rust (`cargo`), e a dedupe baixa cerca de 35 MB na primeira vez.

## Commits

[Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/): `tipo: descrição no imperativo`, com até 50 caracteres no assunto, sem ponto final. Um commit por mudança lógica. Descreva o que mudou e por quê, não a ferramenta que usou.

## Resposta

A meta é responder issues em 72 horas.
