# Questões em aberto

Registro vivo de decisões do mantenedor e de pontos marcados `[VERIFICAR]` no plano de refatoração. As Fases 0 e 1 não usaram rede, então nada em "Verificar antes de depender" foi confirmado em documentação oficial ou em teste real; cada item diz em que fase precisa ser resolvido.

## Decisões pendentes do mantenedor

- Rename do repositório para `FiltroBR`: autorizado em 2026-11-29, mas o `gh repo rename` foi bloqueado pelo hook do ambiente e ainda não foi feito. O README e os cabeçalhos de `dist/` já usam `Esl1h/FiltroBR`, então essas URLs só passam a funcionar depois do rename. Ordem: renomear, publicar as branches e só então fazer o merge no `main`. Manter `filters.txt` por pelo menos 6 meses.
- Seed de `src/allowlist/protected-domains.txt`: tem só os sufixos do setor público (`gov.br`, `jus.br`, `leg.br`, `mp.br`, `mil.br`), sem conferência online. Bancos, adquirentes e Pix entram por PR revisado (Fase 6).

## Decisões tomadas

- 2026-11-29: o nome da lista pública é FiltroBR (arquivos `dist/filtrobr*.txt`) e o repositório pessoal público é `dotfilters`.
- 2026-11-29: o conteúdo `personal` e tudo marcado `ESCOPO` (Ultimate Guitar, Songsterr, TheOldReader, Wikiwand, banners da Wikipedia e os paywalls estrangeiros) saem do `main` e vão para o `dotfilters`. A Fase 2 migra só os sites brasileiros: crusoe, folha, estadão, abril, correio24horas, diariodaregiao e diariopopular. O dgabc fica como regra pessoal.
- 2026-11-29: itens `REVISAR` de anúncios, incômodos e paywall ficam na lista até serem verificados; os `personal` com `REVISAR` saíram.
- 2026-11-29: o `dotfilters` foi publicado em https://github.com/Esl1h/dotfilters e a branch local `archive/personal` foi apagada.
- 2026-11-29: licença das regras mantida em CC0 1.0, que é o padrão adotado desde a Fase 1 (não copiar regras de listas GPL e escrever regras próprias). Reabrir se a preferência for GPLv3.
- Aplicado por padrão, sem objeção registrada: o `Title` dos cabeçalhos usa `FiltroBR: <variante>` em vez do travessão do modelo do plano, por causa da regra global de não usar travessão.
- Aplicado por padrão: `src/network/` e `src/allowlist/exceptions.txt` não existem enquanto não houver regras, para o comentário de um arquivo vazio não aparecer na lista publicada. O build ignora fontes ausentes.

## Estado atual das regras

- Fase 2 feita: nenhuma lista em `dist/` tem `+js(user-*)` ou `trusted-*`, e `user-antipaywall.js` saiu do repositório. As 7 portas estão em `tests/sites.yml`, todas sem teste em navegador.
- As regras migradas não têm comentário de evidência, e a deduplicação contra AdGuard Spanish/Portuguese, EasyList e uBlock filters só entra na Fase 4. Por isso a lista pode ter regras que o upstream já cobre.

## Regras mantidas que a política questiona

Os números `L<n>` são linhas do `filters.txt` no commit `8b06792`, descritas em `tools/inventory.md`.

- `src/annoyances/webmotors.com.br.txt` (L98, L99): `.overlay.overlay--active` e `.modal.modal--open` escondem qualquer modal aberto, inclusive login e checkout.
- `src/paywall/folhadelondrina.com.br.txt` (L282): bloqueia `login.php`, e a política não bloqueia logins.
- `src/paywall/diarinho.com.br.txt` (L286): bloqueia o `admin-ajax.php` do site inteiro.
- `src/paywall/netdeal.com.br.txt` (L275): o Netdeal é uma plataforma de monetização; checar se pertence a anúncios e se o upstream já o cobre.
- `src/annoyances/uol.com.br.txt` (L165): `[id^="yt--"]` pode pegar embeds legítimos.
- `src/ads/bloomberglinea.com.br.txt` (L239): `.p-2.block.video-size-320x180` usa só utilitárias Tailwind.
- As demais marcadas `REVISAR` mantidas (L107, L111, L164, L167, L183, L202, L203, L207, L218, L241, L246) têm propósito não verificado, porque a Fase 0 não abriu as páginas. Em L162, L247 e L248 (`#pianoContentPrimary` e o adwall do Crusoe) a classificação como paywall é inferida.

## Discrepâncias entre o plano e o repositório

- O plano cita cerca de 148 regras em 31 domínios; o `filters.txt` tinha 258 linhas de regra em 66 domínios (contagem aproximada de domínios registráveis).
- Os bugs listados no plano foram confirmados e resolvidos: espaço à esquerda na L331 (a linha foi para o `dotfilters`), `.top-share.noreadme-audima` triplicada (L108 a L110), bloco duplicado do Wikiwand (L83 a L85) e comentário `! UOL.com.br` acima de regras da Gazeta do Povo (L140, que não foi migrado).
- O inventário achou ainda duas redundâncias (L117, L190), descartadas.

## Verificar antes de depender (por fase)

Fase 2, scriptlets padrão (só sites brasileiros). Nada abaixo foi aberto num navegador:
- Se o Brave tem `set-cookie`, `set-constant`, `remove-class`, `remove-attr` e `remove-cookie`, e se aceita o comportamento `stay` em `remove-class` e `remove-attr`.
- Se `remove-cookie` sem argumento apaga todos os cookies, como o `eraseAllCookies()` do script antigo (diariopopular).
- Se o site da Folha tolera o bloqueio de `wall.json`. O script antigo devolvia `{paywall: "off", status: "ok"}`; se o bloqueio não bastar, testar `json-prune-fetch-response` e conferir se o Brave o suporta.
- diariodaregiao: portado só o `:style(display: block)` de `.noticia-texto`. O script antigo escondia a primeira `.conteudo > .row`, e uma regra cosmética esconderia todas. Achar um seletor que pegue só o bloqueio.
- correio24horas e abril: o script antigo repetia a limpeza a cada 1 s e depois de 10 s, e o port usa `stay`; conferir se cobre o que o site injeta tarde.
- O cabeçalho de `filtrobr-paywall.txt` lista jota.info, ft.com, wsj.com e haaretz como inalcançáveis; só jota.info e gauchazh são do Brasil, os demais ficaram fora do escopo.
- Licença do Burlesco, antes de manter regras portadas (também na Fase 3, créditos no cabeçalho da lista `-paywall`).

Fase 3, build. Ferramenta escolhida: `@adguard/agtree` 4.4.0 (`RawFilterListConverter`), fixada em `tools/adguard/`:
- O conversor é só sintático. Ele aceitou `+js(not-a-scriptlet)` e `+js(trusted-set-constant)` sem erro, então a validação de nomes de scriptlet precisa vir do lint da Fase 4.
- Não verificado: se o AdGuard converte `+js()` do uBO sozinho em listas de terceiros (por isso `filtrobr-adguard.txt` já sai convertida), se os clientes AdGuard aceitam `ubo-remove-class` e `ubo-remove-attr` com o argumento `stay`, e o comportamento em um cliente AdGuard real.
- `rpz.txt` passou no `named-checkzone` e `dnsmasq.conf` no `dnsmasq --test`. `unbound.conf` não foi validado, porque o `unbound-checkconf` não está instalado. `wildcard.txt` segue o plano (`*.dominio`); falta confirmar, por cliente, se ele cobre também o domínio sem subdomínio.
- O serial do RPZ é o horário do último commit em `src/network` (1 se não houver histórico git), então o CI precisa de clone completo (`fetch-depth: 0`).
- `dist/domains/` não é gerado enquanto `src/network` estiver vazio; o build avisa e remove a pasta. Os testes usam fixtures em `tests/fixtures/`.

Fase 4, qualidade:
- Se o binding Python `adblock` expõe regras inválidas; se não, comparar a contagem de regras lidas com a de linhas.
- Se a EasyList Portuguese ainda é mantida e se o FilterListBR segue ativo, com URL raw válida.

Fase 5, distribuição:
- Se o Brave segue o redirect 301 do raw do GitHub após o rename (`curl -sIL`).
- Campos atuais do schema de `list_catalog.json` do Brave.
- Endpoint, paginação e limite de entradas da denylist da API do NextDNS.
- Formato e termos de uso da lista "Evite esses Sites" do Procon-SP, antes de usá-la em `src/network/scams.txt`.

Fase 6, ranking de acesso:
- Nome atual dos datasets do CrUX no BigQuery e do campo de rank em buckets.
- Endpoint do Cloudflare Radar e se aceita filtro `location=BR`.

Fase 7, crawler:
- Qual caminho é viável em modo headless: engine adblock-rust via binding Python ou uBO carregado no Chromium do Playwright.

Fase 9, catálogos:
- Requisitos atuais de FilterLists.com, Brave `list_catalog.json`, uBO `assets.json`, `nextdns/metadata`, FiltersRegistry/HostlistsRegistry (a AdGuard pede 50 estrelas, a confirmar), Control D e RethinkDNS.
