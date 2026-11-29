# Questões em aberto

Registro vivo de decisões do mantenedor e de pontos marcados `[VERIFICAR]` no plano de refatoração. A Fase 0 não usou rede, então nada abaixo foi confirmado em documentação oficial ou em teste real; cada item diz em que fase precisa ser resolvido.

## Decisões do mantenedor

- Nome da lista (`<NOME>`): o plano usa o placeholder em arquivos de `dist/`, URLs, cabeçalhos e no rename do repositório. Bloqueia a Fase 1 (README) e a Fase 3 (build).
- Licença das regras: manter CC0 1.0 ou migrar para GPLv3. Bloqueia o cabeçalho gerado (Fase 3). Padrão adotado até a decisão: não copiar regras de listas GPL e escrever regras próprias.
- Destino do conteúdo pessoal: a branch `archive/personal` já existe localmente, sem push. Decidir se ela é publicada ou se o diretório `personal-export/` vai para um repositório privado `brave-personal`.
- Rename do repositório: exige confirmação explícita; planejado para depois da Fase 5, com `filters.txt` mantido por pelo menos 6 meses.
- Escopo dos sites fora do mercado brasileiro (marca `ESCOPO` em `tools/inventory.md`): Ultimate Guitar, Songsterr, TheOldReader, Wikiwand, Wikipedia e a parte estrangeira do anti-paywall. Manter em arquivos próprios, mover para a lista pessoal ou descartar.
- Cabeçalho gerado: o modelo do plano separa `<NOME>` e `<variante>` no `Title` com um travessão (U+2014), o que conflita com a regra global de não usá-lo. Proposta: usar `<NOME>: <variante>`. Decidir na Fase 3.
- Itens `REVISAR` do inventário (48 linhas): propósito não verificado ou decisão de política. A lista está em `tools/inventory.md`.

## Discrepâncias entre o plano e o repositório

- O plano cita cerca de 148 regras em 31 domínios; o `filters.txt` tem 258 linhas de regra em 66 domínios (contagem aproximada de domínios registráveis).
- Os bugs listados no plano foram confirmados: espaço à esquerda na L331, `.top-share.noreadme-audima` triplicada (L108 a L110), bloco duplicado do Wikiwand (L83 a L85) e comentário `! UOL.com.br` acima de regras da Gazeta do Povo (L140).
- Além deles, o inventário achou duas redundâncias (L117, L190), seletores `#header`, `#sidebar`, `#footer` e `[id^=HTML]` que a política proíbe ou que são amplos demais, `||folhadelondrina.com.br/login.php*` (bloqueia login) e `||diarinho.com.br/wp-admin/admin-ajax.php` (bloqueia o AJAX do site inteiro).

## Verificar antes de depender (por fase)

Fase 2, scriptlets padrão:
- Valor aceito pelo Brave em `+js(set-cookie, ec_limit, allow)` para economist.com.
- Suporte do Brave a `json-prune-fetch-response` caso a regra de rede para `wall.json` da Folha não baste.
- Chaves reais de `localStorage` do bloomberg.com para `set-local-storage-item ... $remove$`.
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
