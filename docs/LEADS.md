# Listas de terceiros como pistas

Listas brasileiras antigas ou abandonadas são lidas como pistas, nunca copiadas. Da lista só saem nomes de domínio; o texto das regras é descartado, e cada regra que entra em `src/` é escrita por nós, a partir do que o site vivo mostra, com comentário de evidência.

## Licenças

Verificadas em 2026-11-30 na API do GitHub, nos README e nos cabeçalhos das listas. A API não reconhece licença em nenhum destes repositórios. Isto é leitura técnica, não parecer jurídico, e sem licença o padrão é todos os direitos reservados.

- **EasyList Brasil** (`easylistbrasil/easylistbrasil`): CC BY-SA 4.0, declarada no cabeçalho da lista e no README. É share-alike, então um derivado teria de sair em BY-SA, o que não combina com CC0. Último push em 2021-09-04.
- **easylist-ptbr** (`rafaelsc/easylist-ptbr`, que o README chama de `rbrito/easylist-ptbr`, hoje 404): o README declara "Creative Commons 3.0 Attribution" (CC BY 3.0). A cópia exigiria atribuição, e a dedicação CC0 não cobre material de terceiros. Último push em 2013-07-09.
- **FilterListBR** (`PrivLibSec/FilterListBR`): o repositório só tem um README, sem arquivo de lista e sem licença. Último push em 2021-01-25. Não analisada.
- **adblock_filter_ptbr** (`zoreu/adblock_filter_ptbr`): sem licença no repositório, no README nem no cabeçalho. Mira sites de streaming de filmes e o gerador descobre os domínios espelho por redirecionamento, o que foge da [política](POLICY.md) e não dá para manter. Último push em 2026-10-30.
- **uBlock-filters** (`easylistbrasil/uBlock-filters`): fork de `hant0508/uBlock-filters`, uma lista para sites russos, sem licença. Não é brasileira e foi ignorada.

## Como uma pista vira regra

`tools/leads.py` lê as listas e dá um estado a cada domínio:

- `protected`: está em `src/allowlist/protected-domains.txt`.
- `gone`: NXDOMAIN em todas as tentativas, com e sem `www`. Falha de DNS que não é NXDOMAIN mantém o domínio.
- `covered`: as listas de referência (AdGuard Spanish/Portuguese, EasyList, EasyPrivacy e FiltroBR) já o bloqueiam.
- `lead`: o resto.

O tipo diz de onde veio a pista. `blocked` é regra que bloqueia o host inteiro (`||host^` com opções simples). `partial` é regra de caminho ou com opções como `domain=`; bloquear o host inteiro quebraria sites, então só `blocked` pode virar regra de host. `site` é o site onde uma regra cosmética ou `domain=` valia.

Uma pista só vira regra com as três condições:

1. O host aparece em requisições reais de terceiros num crawl (`tools/crawl/crawl.py`) dos sites do `data/top-sites-br.csv`.
2. Uma checagem independente mostra que ele serve anúncio ou rastreamento, e não infraestrutura do site (CDN, player, login, pagamento).
3. A regra é escrita por nós, em `src/network` ou no arquivo do site, com `! AAAA-MM-DD` e a URL onde o host foi visto.

## Primeira rodada (2026-11-30)

Listas lidas: EasyList Brasil, easylist-ptbr e zoreu. Referência: AdGuard Spanish/Portuguese, EasyList, EasyPrivacy e FiltroBR. Crawl: 89 sites do `data/top-sites-br.csv` até o bucket 5.000 (home e duas páginas internas, sem nenhuma lista ativa).

- 1.145 domínios distintos: 770 `lead`, 280 `gone` e 95 `covered`.
- Entre os 770 leads, 257 vieram de regra de host inteiro, 169 de regra parcial e 369 de regra de site (um domínio pode ter mais de um tipo).
- Só 26 leads foram requisitados de fato no crawl. Os únicos de host inteiro foram três:
  - `doubleclick.net` (43 sites) e `googlesyndication.com` (12 sites): todas as requisições já são bloqueadas pelas listas de referência. A sonda de raiz do `covered` os deixou como lead, provavelmente porque as listas de referência os bloqueiam por caminho.
  - `tinypass.com` (5 sites, 20 requisições abertas): é o fornecedor de paywall Piano, não anúncio. Bloquear o host inteiro é anti-paywall, que só pode ir em `filtrobr-paywall.txt`, e pode afetar o login de assinantes.
- Dos outros 23, 19 vieram de regra parcial sobre infraestrutura dos próprios sites (`glbimg.com`, `cloudfront.net`, `amazonaws.com`, `youtube.com`, `www.google.com`) e 4 são domínios de site (`uol.com.br`, `globo.com`, `facebook.com`, `reddit.com`). Bloquear esses hosts inteiros quebraria sites.

Resultado: as três listas não renderam nenhuma regra de host para o FiltroBR nos sites mais acessados. A amostra é pequena (165 páginas) e só olha os sites do topo; a cauda longa não foi medida.

Dos 369 domínios de site, 25 estão no `data/top-sites-br.csv` (por exemplo `uol.com.br`, `globo.com`, `terra.com.br`, `estadao.com.br`, `mercadolivre.com.br`, `letras.mus.br`). Esses são os que valem uma regra cosmética própria, achada olhando o site vivo.

### O que sobra depois de todas as listas

Segundo crawl dos mesmos 89 sites, agora com AdGuard Spanish/Portuguese, EasyList, EasyPrivacy e FiltroBR ativos: 167 páginas carregadas sem erro.

- **Espaços de anúncio visíveis:** nenhum. A sonda procura caixas de tamanho padrão de anúncio (300x250, 728x90, 970x250 e semelhantes) que ainda aparecem e têm nome de anúncio ou um iframe. A primeira versão achou uma, em `gshow.globo.com`, mas era falso positivo: a classe `content-publication-data` casava com "publi". A regra de nome passou a exigir "publicidade" ou "publicitario", e há um teste para isso.
- **Sobreposições de tela cheia:** 24 páginas em 15 sites. Lidas uma a uma, quase todas são interface legítima ou fora da política: cabeçalho fixo (`exame.com`, `gazetadopovo.com.br`), aviso de cookies (`oantagonista.com.br`), confirmação de maioridade (três sites adultos), gavetas e cartões do próprio produto (`ge.globo.com`, `chavesnamao.com.br`) e aviso de redirecionamento do login (`claro.com.br`).
- **Um caso de política em aberto:** o modal "crie seus anúncios" do `enjoei.com.br`, que trava a rolagem. É autopromoção do próprio site, que a política manda não bloquear, mas a rolagem presa pesa a favor. Não escrevi regra; fica para o mantenedor decidir.

Resultado: nenhuma regra própria saiu desta rodada. Os 25 domínios de site das listas antigas que estão no topo não mostraram anúncio nem incômodo sem cobertura nas 167 páginas. Isso não prova que não existam: a sonda não rola a página (anúncios preguiçosos abaixo da dobra não carregam), só reconhece tamanhos padrão, olha home e duas páginas internas, e o motor não aplica regras procedurais das listas, o que faz o bloqueio parecer menor, não maior. O próximo passo com mais chance de achar lacunas é o crawl completo (`crawl.yml`) até o bucket 50.000, que cobre 1.115 sites e a cauda longa.
