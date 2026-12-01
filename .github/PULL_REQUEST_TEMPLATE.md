## O que muda

Descreva a regra ou a correção e o site afetado.

## Checklist

- [ ] Cada regra nova tem, na linha anterior, um comentário de evidência: uma URL ou uma data `AAAA-MM-DD`.
- [ ] A regra não está nas listas upstream (`python3 tools/dedupe.py --base main` passa).
- [ ] Testei no Brave e no uBlock Origin, com a AdGuard Spanish/Portuguese e a EasyList ligadas, e a página continua utilizável.
- [ ] Respeita a [política](../docs/POLICY.md): não esconde navegação, rodapé, comentários nem barra lateral, não usa `:style()` estético e não toca domínios protegidos.
- [ ] Regra frágil (só hash, `nth-of-type`) leva `! FRAGIL` na linha anterior.
- [ ] Não commitei `dist/`: o `build.yml` gera as listas depois do merge.
- [ ] `scripts/lint.sh main` passa.

## Como testei

URL da página, cliente e versão, e o que mudou na tela (um print ajuda).
