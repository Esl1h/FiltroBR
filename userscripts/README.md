# Userscripts

Filtros não alcançam tudo. Esta página lista o que o `filtrobr-paywall.txt` não cobre e o que cobre só em parte.

## Fora do alcance de um filtro

Estes sites dependem de spoof de User-Agent ou de Referer, que uma lista de filtros não faz:

- jota.info
- gauchazh.clicrbs.com.br

Para eles, instale o [userscript do Burlesco](https://github.com/burlesco/userscript) no Tampermonkey. Ele é a fonte das regras portadas em `filtrobr-paywall.txt`.

## Cobertura parcial ou não verificada

As regras abaixo vieram do antigo `user-antipaywall.js` (commit `8b06792`) e nenhuma foi testada num navegador. A lista completa está em `tests/sites.yml`.

- diariodaregiao.com.br: só o desbloqueio do texto foi portado. O script antigo também escondia a primeira `.conteudo > .row`; uma regra cosmética esconderia todas as linhas que casam, inclusive o artigo.
- folha.uol.com.br: o script antigo devolvia uma resposta falsa para `wall.json`. Agora a requisição é bloqueada na rede, e não se sabe se o site aceita a falha.

O `user-antipaywall.js` não existe mais neste repositório. Uma cópia dele, com os scriptlets de redirect, está em [dotfilters](https://github.com/Esl1h/dotfilters), para uso pessoal.
