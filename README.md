# FiltroBR

Lista de filtros para sites usados por brasileiros: anúncios e incômodos que as listas gerais não cobrem no Brasil. Escrita na sintaxe do uBlock Origin, para o Brave Shields e o uBlock Origin.

[Português](#português) | [English](#english)

## Português

### Escopo

- Mercado brasileiro: sites de notícias, automotivos, finanças e outros acessados no Brasil, incluindo a operação brasileira de empresas estrangeiras. PT-PT é aceito por PR, mas não é alvo.
- Complemento, não substituto: a lista regional padrão para o Brasil é a AdGuard Spanish/Portuguese (no Brave, "Spanish and Portuguese website ad blocker"). Use o FiltroBR junto com ela, com a EasyList e com o uBlock filters. A meta é cobrir só o que essas listas deixam passar.
- A sintaxe é a do uBlock Origin (`:style()`, `:is()` e outras). Não há compatibilidade com o AdBlock Plus.

### Listas

- `filtrobr.txt`: lista principal, com anúncios, incômodos (newsletter, pedidos de assinatura, banners de WhatsApp e Google News, anti-adblock) e exceções. É a que a maioria das pessoas quer.
- `filtrobr-ads.txt`: só anúncios.
- `filtrobr-annoyances.txt`: só incômodos.
- `filtrobr-adguard.txt`: a lista principal convertida para a sintaxe do AdGuard (scriptlets e `:style()`), gerada com o conversor da própria AdGuard (`@adguard/agtree`). Ainda não foi testada num cliente AdGuard.
- `filtrobr-paywall.txt`: anti-paywall, opcional e para uso pessoal. Fica separada porque catálogos padrão não aceitam bypass de paywall. Alguns sites exigem spoof de User-Agent ou Referer e só funcionam com o [userscript do Burlesco](https://github.com/burlesco/userscript) no Tampermonkey. No Brave, regras de rede de primeira parte só valem no modo agressivo do Shields.

O que foi e o que não foi testado em cada cliente está em [`docs/COMPATIBILITY.md`](docs/COMPATIBILITY.md).

### Como assinar

URL principal (jsDelivr):

```
https://cdn.jsdelivr.net/gh/Esl1h/FiltroBR@main/dist/filtrobr.txt
```

Espelho (raw do GitHub):

```
https://raw.githubusercontent.com/Esl1h/FiltroBR/main/dist/filtrobr.txt
```

Versão fixa, que nunca muda: troque `@main` por uma tag, por exemplo `https://cdn.jsdelivr.net/gh/Esl1h/FiltroBR@v2026.11.29.1/dist/filtrobr.txt`. Cada [release](https://github.com/Esl1h/FiltroBR/releases) traz um `SHA256SUMS` com os hashes dos arquivos.

Para as outras listas, troque `filtrobr.txt` por `filtrobr-ads.txt`, `filtrobr-annoyances.txt`, `filtrobr-adguard.txt` ou `filtrobr-paywall.txt`. A URL da anti-paywall fica:

```
https://cdn.jsdelivr.net/gh/Esl1h/FiltroBR@main/dist/filtrobr-paywall.txt
```

- **Brave:** abra `brave://settings/shields/filters`, em "Custom filter lists" clique em "Add filter list" e cole a URL.
- **uBlock Origin (Firefox):** no painel, aba "Listas de filtros", seção "Personalizado", use "Importar...", cole a URL e aplique as mudanças. Serve para o Mullvad Browser também, que já vem com o uBlock Origin.

### Configuração recomendada

- **Brave Shields:** em `brave://settings/shields/filters`, ative "Spanish and Portuguese website ad blocker" (AdGuard) e adicione o FiltroBR.
- **DNS:** escolha um resolvedor e compare com o do seu provedor usando o [DNSbench](https://github.com/Esl1h/DNSbench) ou o [dnsperf.com](https://www.dnsperf.com/#!dns-resolvers). Opções: [NextDNS](https://nextdns.io/?from=yes2mwwr) (o que eu uso) e [Quad9 (Secure w/ ECS)](https://quad9.net/pt/service/service-addresses-and-features/). Para a blocklist, o [HaGeZi Multi PRO](https://github.com/hagezi/dns-blocklists#ledger-multi-pro-extended-protection-recommended-) ([formato adblock](https://cdn.jsdelivr.net/gh/hagezi/dns-blocklists@latest/adblock/pro.txt) ou [formato domains](https://cdn.jsdelivr.net/gh/hagezi/dns-blocklists@latest/wildcard/pro-onlydomains.txt)).
- **Paywall:** `filtrobr-paywall.txt` mais o userscript do Burlesco no Tampermonkey.

### Ainda não existe

Estes itens estão no plano do projeto, mas não foram entregues. Este README só afirma o que já funciona.

- Saídas de DNS (NextDNS, AdGuard Home, Pi-hole, hosts e outras). O gerador existe (`scripts/domains.sh`) e `src/network` tem os primeiros domínios (anúncios, trackers e popups de newsletter do crawl de 2026-12-01), então `dist/domains/` já é gerado. O sync com a API do NextDNS continua pendente de decisão (precisa de secrets e o `PUT` apaga entradas manuais).
- Métrica pública de cobertura. O crawler existe (`tools/crawl/`, workflow manual `crawl.yml`), mas ainda não houve um crawl completo; veja [`docs/COVERAGE.md`](docs/COVERAGE.md).

### Quem assinava o `filters.txt`

O `filters.txt` na raiz continua existindo, idêntico a `dist/filtrobr.txt`, por pelo menos 6 meses. Ele traz só a lista principal: o anti-paywall mudou para `filtrobr-paywall.txt`, e os redirects para frontends alternativos, o restyle de sites e as regras pessoais saíram da lista pública.

### Contribuir

Veja a [política de conteúdo](docs/POLICY.md) antes de propor uma regra. Anúncio não bloqueado, falso positivo ou paywall: abra uma [issue](https://github.com/Esl1h/FiltroBR/issues) com a URL, o navegador e as listas ativas.

Para gerar as listas localmente: `npm ci --prefix tools/adguard && scripts/build.sh`. O `check.yml` roda as checagens abaixo em todo pull request e push; para rodá-las na sua máquina:

```
scripts/lint.sh main
cargo run --locked --release --manifest-path tools/compile_check/Cargo.toml -- dist/filtrobr.txt dist/filtrobr-ads.txt dist/filtrobr-annoyances.txt dist/filtrobr-paywall.txt
python3 tools/scriptlets_check.py
python3 tools/dedupe.py --base main
scripts/live-domains.sh main
```

Não commite `dist/`: o `build.yml` o reconstrói e commita na `main` depois do merge, e o `check.yml` roda as checagens sobre as listas geradas da sua branch.

Os testes ficam em `tests/` (`tests/*.sh` e `python3 -m unittest discover -s tests -p 'test_*.py'`). O `compile_check` precisa do Rust (`cargo`), e a dedupe baixa cerca de 35 MB na primeira vez, com cache por ETag em `.cache/`.

### Licença

As regras são CC0 1.0 ([`LICENSE`](LICENSE)). Os scripts de build são MIT ([`LICENSE-MIT`](LICENSE-MIT)).

## English

FiltroBR is a filter list for sites used by Brazilians: ads and annoyances that general lists miss in Brazil. It is written in uBlock Origin syntax for Brave Shields and uBlock Origin. It is not compatible with AdBlock Plus.

It complements, and does not replace, AdGuard Spanish/Portuguese (shown in Brave as "Spanish and Portuguese website ad blocker"), EasyList and uBlock filters.

- `filtrobr.txt`: main list (ads, annoyances, exceptions).
- `filtrobr-ads.txt` and `filtrobr-annoyances.txt`: each half on its own.
- `filtrobr-adguard.txt`: the main list converted to AdGuard syntax with AdGuard's own converter (`@adguard/agtree`). Not yet tested in an AdGuard client.
- `filtrobr-paywall.txt`: optional paywall bypass for personal use, kept apart because standard catalogs do not accept it. Some sites need User-Agent or Referer spoofing and only work with the [Burlesco userscript](https://github.com/burlesco/userscript) in Tampermonkey.

Subscribe with `https://cdn.jsdelivr.net/gh/Esl1h/FiltroBR@main/dist/filtrobr.txt` (mirror: `https://raw.githubusercontent.com/Esl1h/FiltroBR/main/dist/filtrobr.txt`; paywall bypass: `https://cdn.jsdelivr.net/gh/Esl1h/FiltroBR@main/dist/filtrobr-paywall.txt`). In Brave, add it under `brave://settings/shields/filters`; in uBlock Origin, use "Import..." in the "Filter lists" tab. This covers Mullvad Browser too, which ships with uBlock Origin.

The DNS formats are generated from `src/network`, which now holds the first domains (ads, trackers and newsletter popups from the 2026-12-01 crawl), so `dist/domains/` is produced. The NextDNS sync is still pending a maintainer decision (needs secrets, and its `PUT` wipes manual entries). The crawl has run in full once (bucket 50.000, 2026-12-01); the report still lands only as a run artifact, not in `docs/COVERAGE.md`. A GitHub Actions workflow checks every pull request: rule policy, parser compile check, scriptlet names, upstream duplicates and dead domains. Existing subscribers of `filters.txt` keep working for at least 6 months; it mirrors the main list only.

Read the [content policy](docs/POLICY.md) before proposing a rule. Rules are CC0 1.0; build scripts are MIT.
