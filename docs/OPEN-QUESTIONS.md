# Questões em aberto

Registro vivo de decisões do mantenedor e de pontos marcados `[VERIFICAR]` no plano de refatoração. As Fases 0 e 1 não usaram rede, então nada em "Verificar antes de depender" foi confirmado em documentação oficial ou em teste real; cada item diz em que fase precisa ser resolvido.

## Decisões pendentes do mantenedor

- Licença das regras: manter CC0 1.0 ou migrar para GPLv3. Os cabeçalhos gerados apontam hoje para o `LICENSE` atual (CC0). Padrão adotado até a decisão: não copiar regras de listas GPL e escrever regras próprias.
- Rename do repositório para `FiltroBR`: exige confirmação explícita. O README e os cabeçalhos de `dist/` já usam `Esl1h/FiltroBR`, então essas URLs só passam a funcionar depois do rename. Ordem sugerida: renomear, publicar esta branch e só então fazer o merge no `main`. Manter `filters.txt` por pelo menos 6 meses.
- Publicação do `dotfilters`: o repositório existe só localmente, em `~/GIT/dotfilters`, com quatro commits e sem remote. Criar o repositório público e fazer o push é com o mantenedor. Depois disso, a branch `archive/personal` pode ser apagada.
- Seed de `src/allowlist/protected-domains.txt`: tem só os sufixos do setor público (`gov.br`, `jus.br`, `leg.br`, `mp.br`, `mil.br`), sem conferência online. Bancos, adquirentes e Pix entram por PR revisado (Fase 6).

## Decisões tomadas

- 2026-11-29: o nome da lista pública é FiltroBR (arquivos `dist/filtrobr*.txt`) e o repositório pessoal público é `dotfilters`.
- 2026-11-29: o conteúdo `personal` e tudo marcado `ESCOPO` (Ultimate Guitar, Songsterr, TheOldReader, Wikiwand, banners da Wikipedia e os paywalls estrangeiros) saem do `main` e vão para o `dotfilters`. A Fase 2 migra só os sites brasileiros: crusoe, folha, estadão, abril, correio24horas, diariodaregiao e diariopopular. O dgabc fica como regra pessoal.
- 2026-11-29: itens `REVISAR` de anúncios, incômodos e paywall ficam na lista até serem verificados; os `personal` com `REVISAR` saíram.
- Aplicado por padrão, sem objeção registrada: o `Title` dos cabeçalhos usa `FiltroBR: <variante>` em vez do travessão do modelo do plano, por causa da regra global de não usar travessão.
- Aplicado por padrão: `src/network/` e `src/allowlist/exceptions.txt` não existem enquanto não houver regras, para o comentário de um arquivo vazio não aparecer na lista publicada. O build ignora fontes ausentes.

## Estado intermediário até a Fase 2

- `filtrobr-paywall.txt` ainda tem 7 linhas `+js(user-antipaywall.js)`, cada uma marcada com `! TODO(phase 2)`. Em outros navegadores elas não fazem nada, porque scriptlets `user-*` são locais. O `user-antipaywall.js` continua na raiz como fonte da migração.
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

Fase 2, scriptlets padrão (só sites brasileiros):
- Suporte do Brave a `json-prune-fetch-response` caso a regra de rede para `wall.json` da Folha não baste.
- Licença do Burlesco, antes de manter regras portadas (também na Fase 3, créditos no cabeçalho da lista `-paywall`).

Fase 3, build:
- Ferramenta de conversão para a sintaxe AdGuard (AGTree/AGLint ou FiltersCompiler) e se o AdGuard converte `+js()` do uBO automaticamente em listas de terceiros.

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
