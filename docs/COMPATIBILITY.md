# Compatibilidade

Gerado por `scripts/compat.sh` a partir de `tools/compat.yml`; não edite à mão. Cada cliente diz o que foi executado e o que não foi. "Não testado em cliente real" significa que ninguém carregou a lista no cliente e conferiu o efeito.

## Brave Shields

- Listas: filtrobr.txt, filtrobr-ads.txt, filtrobr-annoyances.txt, filtrobr-paywall.txt
- Estado: não testado em cliente real
- Verificado: as regras são aceitas pelo parser do crate adblock-rust 0.13.6 (tools/compile_check, rodado no CI)
- Não verificado: carregar as listas num Brave real; a versão do adblock-rust e as features que o Brave compila hoje; scriptlets e operadores em execução

## uBlock Origin

- Listas: filtrobr.txt, filtrobr-ads.txt, filtrobr-annoyances.txt, filtrobr-paywall.txt
- Estado: não testado em cliente real
- Verificado: todos os nomes de scriptlet existem na wiki do uBO e nenhum é user-* ou trusted-* (tools/scriptlets_check.py, rodado no CI)
- Não verificado: carregar as listas no uBO; remove-class e remove-attr, usados nas listas anti-paywall, estão obsoletos na wiki

## AdGuard

- Listas: filtrobr-adguard.txt
- Estado: não testado em cliente real
- Verificado: a lista é gerada pelo conversor oficial @adguard/agtree 4.4.0 a cada build
- Não verificado: carregar a lista num cliente AdGuard; o conversor é só sintático e aceita até nome de scriptlet que não existe

## Resolvedores DNS (NextDNS, AdGuard Home, Pi-hole, dnsmasq, Unbound, RPZ)

- Listas: dist/domains/, gerado só quando src/network tiver domínios (hoje não tem)
- Estado: não testado em cliente real
- Verificado: o gerador roda sobre as fixtures de tests/; numa execução local o RPZ passou no named-checkzone e o dnsmasq.conf no dnsmasq --test, mas o CI não tem essas ferramentas e pula a validação
- Não verificado: unbound.conf; se wildcard.txt cobre também o domínio sem subdomínio em cada cliente; carregar a saída em qualquer resolvedor
