# Questões em aberto

Registro vivo de decisões do mantenedor e de pontos marcados `[VERIFICAR]` no plano de refatoração. As Fases 0 e 1 não usaram rede, então nada em "Verificar antes de depender" foi confirmado em documentação oficial ou em teste real; cada item diz em que fase precisa ser resolvido.

## Decisões pendentes do mantenedor

- Rename do repositório para `FiltroBR`: autorizado em 2026-11-29, mas o `gh repo rename` foi bloqueado pelo hook do ambiente e ainda não foi feito. O README e os cabeçalhos de `dist/` já usam `Esl1h/FiltroBR`, então essas URLs só passam a funcionar depois do rename. Ordem: renomear, publicar as branches e só então fazer o merge no `main`. Manter `filters.txt` por pelo menos 6 meses.
- Seed de `src/allowlist/protected-domains.txt`: tem só os sufixos do setor público (`gov.br`, `jus.br`, `leg.br`, `mp.br`, `mil.br`), sem conferência online. Bancos, adquirentes e Pix entram por PR revisado (Fase 6).
- Listas brasileiras antigas como pistas ([LEADS](LEADS.md)): as licenças foram lidas em 2026-11-30, mas não há parecer jurídico sobre onde termina "pista" e começa "cópia". Hoje só saem nomes de domínio. Pedir aos mantenedores da EasyList Brasil (CC BY-SA 4.0, parada desde 2021) um aval de relicenciamento é uma opção, e a issue só sai com sua confirmação.
- Modal "crie seus anúncios" do `enjoei.com.br`: trava a rolagem e é autopromoção do próprio site. A política manda não bloquear autopromoção leve. Sem regra até você decidir.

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

- Verificado em 2026-12-01 (navegador real, cada item com a página aberta e inspecionada):
  - `webmotors.com.br` (L98, L99 e `.modal--financing`): as classes `overlay--active`, `modal--open` e `modal--financing` não existem mais nem no DOM nem nos 448 KB de CSS do site (redesign). Os três seletores estão mortos e as regras saíram; o arquivo `src/annoyances/webmotors.com.br.txt` foi apagado. Se o modal voltar com novas classes, regra nova com evidência.
  - `folhadelondrina.com.br` (L282): um artigo real carrega completo, sem redirecionamento a `login.php`, com o conteúdo legível. A regra que bloqueava `login.php` viola a política (logins) e não se justifica mais; removida junto com o arquivo. Se o muro por número de artigos voltar a redirecionar, regra nova com evidência.
  - `diarinho.com.br` (L286): o domínio agora só responde 301 para `www.diarinho.net`, que não faz requisição a `admin-ajax.php` na home. Regra morta no domínio velho; arquivo apagado. Regras para o `.net` só com evidência do muro no domínio novo.
  - `netdeal.com.br` (L275): sem cobertura upstream (dedupe de 2026-12-01: 0 de 122 regras iguais, netdeal não consta) e sem ocorrência no HTML das homes de infomoney, moneytimes e seudinheiro. Mantida: está só em `filtrobr-paywall.txt` (uso pessoal). Decisão final pendente do mantenedor.
  - `bloomberglinea.com.br` (L239): o seletor Tailwind esconde o player de vídeo do próprio site (contêiner Arc/Powa com botão "Fechar"), não um anúncio. Removida. `#lazy_81337` fica para verificação em artigo.
- `src/annoyances/uol.com.br.txt` (L165): `[id^="yt--"]` pode pegar embeds legítimos.
- As demais marcadas `REVISAR` mantidas (L107, L111, L164, L167, L183, L202, L203, L207, L218, L241, L246) têm propósito não verificado, porque a Fase 0 não abriu as páginas. Em L162, L247 e L248 (`#pianoContentPrimary` e o adwall do Crusoe) a classificação como paywall é inferida.

- O cabeçalho de `filtrobr-paywall.txt` lista jota.info, ft.com, wsj.com e haaretz como inalcançáveis; só jota.info e gauchazh são do Brasil, os demais ficaram fora do escopo.
- Licença do Burlesco, antes de manter regras portadas (também na Fase 3, créditos no cabeçalho da lista `-paywall`).

Seletor morto por 30 dias sai (POLICY). O crawl de 2026-12-01 mediu mortos: `#m9vmr4zn3fe .cardAd`, `#m9vmr52a` e `#mfne933n` (origem: `src/ads/receiteria.com.br.txt`). Ficam observados até 2026-12-31.

Nota do crawl de fumaça de 2026-12-01 (bucket 1000, run 46682816256): os "possíveis quebras" em g1.globo.com, ge.globo.com e servicos.terra.com.br são ruído (texto idêntico, ±1 erro de console); o de shopee.com.br é o site que direcionou a carga para `verify/captcha` (detecção de bot), não uma quebra das regras.

## Discrepâncias entre o plano e o repositório

- O plano cita cerca de 148 regras em 31 domínios; o `filters.txt` tinha 258 linhas de regra em 66 domínios (contagem aproximada de domínios registráveis).
- Os bugs listados no plano foram confirmados e resolvidos: espaço à esquerda na L331 (a linha foi para o `dotfilters`), `.top-share.noreadme-audima` triplicada (L108 a L110), bloco duplicado do Wikiwand (L83 a L85) e comentário `! UOL.com.br` acima de regras da Gazeta do Povo (L140, que não foi migrado).
- O inventário achou ainda duas redundâncias (L117, L190), descartadas.

## Verificar antes de depender (por fase)

Fase 2, scriptlets padrão (só sites brasileiros). Nada abaixo foi aberto num navegador:
- No lado do uBO, `tools/scriptlets_check.py` confirmou na wiki: `set-cookie`, `set-constant` e `remove-cookie` existem; `remove-class` e `remove-attr` existem mas estão obsoletos, substituídos pelos operadores `:remove-class()` e `:remove-attr()`, que o parser do adblock-rust 0.13.6 aceita. A wiki documenta o argumento `stay`. Não verificado: se o Brave tem esses scriptlets e operadores em execução. Migrar abril e correio24horas para os operadores quando houver teste num Brave real.
- `remove-cookie`: a wiki marca o parâmetro como opcional, mas não diz que sem argumento apaga todos os cookies, como o `eraseAllCookies()` do script antigo (diariopopular). Não verificado. A wiki avisa que cookies de domínio de nível mais alto não são removidos.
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

Fase 4, qualidade. Decisões e o que ficou sem verificar:
- O binding Python `adblock` não foi usado. A versão do PyPI é a 0.6.0, de julho de 2022: ignora em silêncio as regras que não entende, não expõe erro por regra e ignorou `:remove-class()` e `:has-text()`, que o motor atual aceita. `tools/compile_check` usa o crate Rust `adblock` 0.13.6 (2026-11-17), com `parse_filter`, que dá o motivo de cada rejeição, e com `css-validation`. Não verificado: a versão do adblock-rust e as features que o Brave compila hoje.
- O parser aceita nome de operador inexistente (`:bogus-operator()`) e `:style(color)` sem valor, e o AGLint também não pega. Nada na Fase 4 valida isso.
- `tools/scriptlets_check.py` lê os títulos `### nome.js` da wiki do uBO. Se o formato mudar, ele falha avisando (menos de 50 nomes lidos).
- EasyList Portuguese segue mantida (repositório atualizado em 2026-11-09), com o URL `https://easylist-downloads.adblockplus.org/easylistportuguese.txt`. O FilterListBR (PrivLibSec) está parado desde 2021 e não é usado.
- IDs da AdGuard confirmados pelo título da lista: 9 Spanish/Portuguese, 2 Base + EasyList, 3 Tracking Protection, 14 Annoyances.
- `tools/dedupe.py` só acha cópia exata depois de normalizar; uma regra genérica upstream que cubra a nossa passa despercebida. Resultado de 2026-11-29: 0 de 122 regras iguais às das 11 listas upstream (com controle positivo, regras reais da AdGuard foram achadas).
- `scripts/live-domains.sh` é sequencial e, no modo PR, só compara domínios ASCII. Sem domínios em `src/network`, o modo PR foi verificado num clone com commits de teste, não por teste automático.
- `check.yml` rodou no GitHub em 2026-11-29 na branch `feat/quality-checks`: verde em 1m12s. Uma branch descartável com a regra `abril.com.br##.ads[` falhou no AGLint, dentro do passo "Tests", com arquivo, linha e coluna. A mesma regra também é rejeitada pelo `compile_check` (testado só localmente, porque o AGLint para o job antes).
- No CI, `named-checkzone` e `dnsmasq` não estão instalados, então `tests/domains.sh` pula a validação do RPZ e do dnsmasq (só roda na máquina do mantenedor).
- Dependabot, alerta 1 (high): `zod` 3.24.4, dependência transitiva de `@adguard/agtree` 4.4.0 e `@adguard/aglint` 3.0.3 (resumo: pode esgotar memória ao validar coleções grandes). A versão corrigida é a 4.6.6 e os dois pacotes já estão na última versão. Roda só no build e no CI, sobre texto do próprio repositório. Não forcei `overrides` para zod 4, porque pode quebrar o conversor. Reavaliar quando a AdGuard publicar versão nova.

Fase 5, distribuição:
- Se o Brave segue o redirect do raw do GitHub após o rename. Em 2026-11-29 o `curl -sIL` da URL antiga (`Brave-Filters-and-Scriptlets/main/filters.txt`) respondeu 200; falta testar no Brave.
- Campos atuais do schema de `list_catalog.json` do Brave.
- NextDNS, lido em https://nextdns.github.io/api/ em 2026-11-29 (a página marca a API como beta): cabeçalho `X-Api-Key`; `POST /profiles/:profile/denylist` adiciona uma entrada `{"id": "dominio"}`; `PUT` no mesmo caminho substitui a denylist inteira, inclusive as entradas manuais do usuário; limite de 5.000 entradas por perfil, com erro 400 `listLimitExceeded` ao passar; arrays paginados por `meta.pagination.cursor` e `limit`; domínio inválido volta como 200 com `errors`. A página não diz nada sobre rate limit, nem o formato do corpo do `PUT`, nem se o `GET` da denylist é paginado. `nextdns-sync.yml` não foi escrito: precisa dos secrets `NEXTDNS_API_KEY` e `NEXTDNS_PROFILE_ID`, `src/network` está vazio e um `PUT` apagaria entradas manuais. Decisão do mantenedor pendente.
- `build.yml` foi testado só localmente: os passos "Commit dist/" e "Release" foram extraídos do YAML e rodados num clone com remoto local e um `gh` falso (sem mudança não commita; com mudança commita só `dist/` e `filters.txt` como o bot; a tag `vYYYY.MM.DD.N` usa o maior N do dia, em ordem numérica; o `SHA256SUMS` confere com `sha256sum -c`). Verificado no GitHub em 2026-11-29: o caminho sem mudança (execução na `main` que não commitou nada) e a release `v2026.11.29.1`, criada por `workflow_dispatch` com `release: true`: 6 assets, `SHA256SUMS` conferido com `sha256sum -c` num download limpo, tag em `0ee1fc3` (a `main` na hora) e a URL do jsDelivr fixada na tag serve conteúdo idêntico ao de `dist/`. Não verificado: o caminho com mudança de fonte, ou seja, o push do bot com o `GITHUB_TOKEN` na `main` (a `main` não tem proteção e o padrão do repositório para workflows é só leitura, por isso o job declara `contents: write`) e o purge depois dele; e o job `mirror` do Codeberg, que nunca rodou e fica desligado até existir a variável `CODEBERG_REPO`.
- jsDelivr: o `@main` fica em cache por até 12 horas (README do jsDelivr). Em 2026-11-29 o conteúdo servido era idêntico ao do raw. O `GET https://purge.jsdelivr.net/gh/Esl1h/FiltroBR@main/dist/<arquivo>` respondeu 200 com `status: finished` e Cloudflare e Fastly `true`, sem autenticação, mas a documentação do purge só carrega por JavaScript e não pôde ser lida; o README do jsDelivr fala em semver válido e acesso por e-mail. Não verificado: se o purge de branch realmente atualiza o conteúdo servido. O passo só avisa quando o status não é 200.
- `docs/COMPATIBILITY.md` é gerado de `tools/compat.yml`, e nenhum cliente consta como testado em cliente real.
- Formato e termos de uso da lista "Evite esses Sites" do Procon-SP, antes de usá-la em `src/network/scams.txt`.

Fase 6, ranking de acesso:
- Escolha sem credenciais (decisão tomada em 2026-11-29): a fonte é a lista global do CrUX em https://github.com/zakird/crux-top-lists (`data/global/current.csv.gz`), filtrada por `.br` e por `data/br-brands.txt`. É uma aproximação: o ranking é global, não do Brasil, e sites brasileiros em `.com` só entram se estiverem em `br-brands.txt` (semeado com os domínios de `src/`, mais `r7.com` e `metropoles.com`, que não foram conferidos). Resultado de 2026-11-29: 1361 origens até o bucket 50000 (20 no bucket 1000, 105 até 5000, 231 até 10000) e 17 sugestões de domínios protegidos.
- Valores reais de `rank` na lista global: 1000, 5000, 10000, 50000, 100000, 500000 e 1000000. O README do repositório da lista cita menos valores, então vale o dado.
- CrUX no BigQuery, lido em https://developer.chrome.com/docs/crux/bigquery em 2026-11-29: tabelas mensais `chrome-ux-report.all.YYYYMM` e `chrome-ux-report.country_CC.YYYYMM`, e os datasets `experimental.global` e `experimental.country` (com a coluna `yyyymm`). A página não mostra o campo `experimental.popularity.rank` nem os valores dele, e não declara licença. Não verificado: uma consulta real, o secret `GCP_SA_KEY` e se o campo de rank segue válido. Sem o BigQuery, não há ranking por país.
- Licença dos dados: nem o repositório da lista nem a documentação do CrUX declaram licença. A página do Tranco descreve o CrUX como CC BY-SA 4.0, sem fonte do Google. Por precaução, `data/README.md` manda tratar os arquivos como CC BY-SA 4.0 com atribuição, e não como CC0. Decisão do mantenedor pendente: manter os CSVs no git ou publicá-los só como artefato.
- Cloudflare Radar não foi implementado: a página oficial diz que os dados da API são CC BY-NC 4.0 (uso não comercial), o que não combina com dados num repositório aberto e reutilizável, e a documentação consultada não mostra o endpoint de ranking nem filtro por localização. O Tranco padrão também usa o Radar entre as fontes, então ficou de fora.
- Categorias: só heurística por palavras no domínio. Em 2026-11-29, 892 de 1361 origens ficaram em `outros`, e `br.guiadebancos.com.br` entrou em `bancos` por engano (a revisão por PR filtra). A classificação por IA fica para a Fase 8.
- `coverage.yml` foi testado só localmente: o passo que abre o PR rodou num clone com remoto local e `gh` falso (sem mudança, com mudança, e branch do mês já existente), e nunca no GitHub. Ele só funciona depois que o mantenedor ligar, em Settings, Actions, General, "Allow GitHub Actions to create and approve pull requests" (hoje `can_approve_pull_request_reviews` é `false`). Sem isso, o passo falha depois de empurrar a branch.

Fase 7, crawler:
- Decidido em 2026-11-29: o motor é o crate `adblock` 0.13.6 num processo próprio (`tools/engine_eval`, protocolo de uma linha por pergunta), com o Playwright interceptando as requisições (abortadas quando o motor bloqueia) e injetando os seletores de esconder como stylesheet construída (`adoptedStyleSheets`). Verificado: com a CSP `style-src 'self'`, `add_style_tag` falha e `adoptedStyleSheets` esconde o elemento. O uBO Lite não foi usado: o README dele não menciona listas personalizadas (não verificado se suporta) e a instalação sem a loja não está documentada.
- Limites do motor: regras procedurais (`:style()`, `:has-text()`, `:remove()`) e scriptlets não são aplicados, então o crawl subestima o que um Brave real bloqueia. Seletores genéricos entram por `hidden_class_id_selectors`.
- Conduta do crawler: user agent `FiltroBR-crawler (+URL do projeto)`, robots.txt respeitado (4xx libera, 5xx bloqueia, sem resposta libera), 1 página por segundo por host, contexto novo sem cookies a cada carga, sem login, e categorias `governo` e `bancos` fora do crawl, porque são domínios protegidos.
- Teste de fumaça de 2026-11-29 (3 sites, 27 cargas): o `noticias.uol.com.br` respondeu 403 ao user agent do projeto, então páginas com status 400 ou mais contam como falha. O texto principal varia muito entre cargas do mesmo site (g1: 7431, 7059 e 9281 caracteres em configurações diferentes), então a regra de queda de 20% e a de erros de console novos geram falsos positivos: 1 de 6 páginas foi sinalizada sem que o FiltroBR tivesse regra de rede nem seletor que casasse. A lista de "possíveis quebras" é de candidatas para olhar, não veredito; medir a variação natural com cargas repetidas fica pendente.
- A métrica "% de páginas sem requisições a anúncios conhecidos" satura em 0% (a referência são as 11 listas upstream, e toda página real tem algo fora das recomendadas), então o relatório traz também a média de requisições a anúncios conhecidos por página: 66,0 sem listas, 2,7 com as recomendadas e 2,7 com o FiltroBR no teste de fumaça (6 páginas da Globo; `src/network` está vazio).
- Não feito da Fase 7: screenshots como artefato, extração de texto com Readability (usa `innerText`), CLS (é gravado no registro, mas não entra no relatório), a regra de 30 dias seguidos com 0 matches para `seletor-morto` (precisa de histórico entre execuções), a verificação diária dos `! FRAGIL`, abrir issues `seletor-morto` e `possivel-quebra`, o painel no GitHub Pages e o badge no README. Nenhum crawl completo de 200 sites rodou.
- `crawl.yml` (manual, 4 shards e um job de relatório) e o teste de navegador do `check.yml` nunca rodaram no GitHub; localmente o teste de navegador passa com o Chromium do Playwright 1.65.2.

Fase 9, catálogos:
- Requisitos lidos em 2026-11-29 estão em `docs/ROADMAP.md`. Correções ao plano: o `nextdns/metadata` não existe (o repositório é `nextdns/blocklists`); a AdGuard confirma 50 estrelas, 6 meses de suporte e 10 atualizações por mês, e rejeita listas com bypass de paywall; o uBO diz que pedidos de nova lista no tracker não são permitidos. Sem critérios escritos: FilterLists.com e Brave. Não pesquisados: HostlistsRegistry (o README do FiltersRegistry não o menciona), Control D e RethinkDNS. Nada foi enviado a catálogo algum.
- Os formulários de issue, o template de PR e o `dependabot.yml` só foram validados localmente (o YAML lê e há teste dos campos obrigatórios); o GitHub ainda não os processou, então o `dependabot.yml` pode ter erro de chave que só aparece lá.
- Ações que só o mantenedor pode fazer: ligar o Discussions; ligar "Allow GitHub Actions to create and approve pull requests" (o `coverage.yml` precisa); e criar os labels que os formulários usam, por exemplo `for l in anuncio falso-positivo paywall novo-site cliente:brave cliente:ubo cliente:adguard cliente:dns triagem ia-candidato seletor-morto possivel-quebra; do gh label create "$l" --repo Esl1h/FiltroBR; done`. Sem o label criado, o GitHub não aplica o do formulário.
