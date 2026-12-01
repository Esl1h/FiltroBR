# Roteiro de inclusão em catálogos

Nada foi enviado a nenhum catálogo. Os requisitos abaixo foram lidos em 2026-11-29 nas páginas dos próprios projetos; confira de novo antes de cada pedido. Só a lista principal (`filtrobr.txt`) e, quando fizer sentido, a `filtrobr-adguard.txt` entram em catálogos. A `filtrobr-paywall.txt` nunca entra, e a política já a mantém separada por isso.

## Onde o projeto está

- Repositório público, com Issues ligadas e Discussions desligado; 9 estrelas; licença CC0.
- Uma release publicada (`v2026.11.29.1`), com `SHA256SUMS`.
- Nenhuma regra foi testada num Brave, num uBlock Origin ou num AdGuard reais (veja [COMPATIBILIDADE](COMPATIBILITY.md)).
- Não existe métrica pública de cobertura: nenhum crawl completo rodou ([COBERTURA](COVERAGE.md)).
- A lista só teve uma versão publicada, então a frequência de atualização ainda não pode ser demonstrada.

## Na ordem

### 1. FilterLists.com

- Como pedir: pull request em `services/Directory/data` do repositório `collinbarrett/FilterLists`, seguindo o modelo de dados, com o JSON ordenado pelo `lint.sh` e uma migração do Entity Framework; ou uma issue com todos os campos do modelo.
- É um diretório de descoberta: não hospeda a lista e não mantém as regras.
- O README não fixa critérios de aceitação. Não verificado: se há algum critério não escrito.

### 2. Brave `list_catalog.json`

- O repositório é `brave/adblock-resources`. O processo documentado é interno: um script gera o UUID e as chaves do componente, a chave privada vai para um cofre da Brave e há um wiki em outro repositório da empresa.
- O README não diz se terceiros podem pedir inclusão, nem quais critérios valem.
- Campos de uma entrada: `uuid`, `title`, `desc`, `langs`, `component_id`, `base64_public_key`, `list_text_component` e `sources` (cada fonte com `url`, `title`, `format` e `support_url`), além de opcionais como `default_enabled` e `platforms`.
- Próximo passo: perguntar numa issue do `brave/adblock-resources` se aceitam listas de terceiros e com que critérios.

### 3. uBlock Origin `assets.json`

- O README do `uBlockOrigin/uAssets` diz: "New filter list requests in the issue tracker are not permitted and will be declined and closed."
- O processo para entrar no `assets.json` não está descrito, então não há o que pedir. Quem quiser usar importa a URL pelo painel do uBlock Origin.
- Caminho que existe: corrigir regras no EasyList, que o projeto prefere.

### 4. NextDNS

- O repositório `nextdns/metadata` citado no plano não existe. O repositório de definições é `nextdns/blocklists`.
- Como pedir, segundo o README: abrir uma issue com a página do projeto e a URL direta da fonte; eles priorizam listas populares e mantidas.
- Pré-requisito nosso: saídas de DNS publicadas. Hoje `src/network` está vazio e `dist/domains/` não é gerado.

### 5. AdGuard FiltersRegistry e HostlistsRegistry

Requisitos do FiltersRegistry (README):

- Com repositório no GitHub, pelo menos 50 estrelas (hoje 9).
- Mantida de forma ativa por pelo menos 6 meses e com pelo menos 10 atualizações por mês. Uma lista sem suporte por um ano é removida.
- Legal. Listas com bypass de paywall são rejeitadas explicitamente.
- Sem duplicar nem conflitar com listas já incluídas; em caso de sobreposição, vence a que cobre mais das regras em disputa. A dedupe do FiltroBR contra a AdGuard Spanish/Portuguese achou 0 regras iguais em 122, mas só detecta cópia exata.
- Deve funcionar com a sintaxe da AdGuard (`filtrobr-adguard.txt`, ainda sem teste num cliente AdGuard).
- A página não descreve como enviar o pedido, e não menciona o HostlistsRegistry. Não verificado.

### 6. Control D e RethinkDNS

Não pesquisados. Não verificado: requisitos e processo de cada um.

## Antes de pedir a qualquer um

- Testar as listas num Brave, num uBlock Origin e num AdGuard reais e registrar em `docs/COMPATIBILITY.md`.
- Publicar a primeira métrica de cobertura com um crawl completo.
- Manter a lista atualizada por alguns meses, com releases e histórico visível.
- Ligar o Discussions no repositório (configuração do mantenedor, não dá para fazer por arquivo).
