# Política de conteúdo

O que o FiltroBR bloqueia, o que nunca bloqueia e quando uma regra sai.

## O que bloqueia

- Anúncios: display, nativos e "conteúdo patrocinado" de widgets como Outbrain e Taboola.
- Trackers.
- Modais de newsletter e de assinatura que ninguém pediu.
- Banners de "siga no WhatsApp" e "siga no Google News".
- Autoplay de vídeo publicitário.
- Anti-adblock.
- Domínios de golpe (Pix, boleto, lojas falsas), somente com evidência.

## O que não bloqueia

- Navegação, rodapé e comentários.
- Conteúdo editorial e autopromoção leve do próprio site.
- Logins, checkout e recursos de acessibilidade (botões de acessibilidade, players de leitura).
- gov.br, bancos, adquirentes, Pix e saúde (SUS, planos).

Os domínios protegidos ficam em `src/allowlist/protected-domains.txt`. Nenhuma saída de DNS pode bloqueá-los, nem em subdomínios.

## Anti-paywall

Só existe em `filtrobr-paywall.txt`, que é opcional e para uso pessoal. Nunca entra na lista principal: catálogos padrão não aceitam bypass de paywall, e misturar as duas impediria a inclusão da principal.

Sites que exigem spoof de User-Agent ou Referer (jota.info, ft.com, wsj.com, haaretz, gauchazh) não são alcançáveis por filtro. Para esses, use o userscript do Burlesco no Tampermonkey.

## Como as regras são escritas

- Um arquivo por domínio registrável em `src/ads`, `src/annoyances` e `src/paywall`, começando por `! === <site> ===`.
- Regra que não é óbvia leva, na linha anterior, um comentário de evidência: link de issue, URL de exemplo ou data de observação, como `! 2026-11-28 https://exemplo.com.br/artigo`.
- Regra frágil (só hash, `nth-of-type`) leva `! FRAGIL` na linha anterior. O monitor de seletores olha essas primeiro.
- Proibido: regra genérica sem domínio (`##.ad`), a menos que esta política a justifique; regra que esconda navegação, rodapé ou comentários (`#footer`, `nav`, `#comments`, `.mw-sidebar` e equivalentes); `:style()` estético.
- Permitido: `:style()` funcional, como destravar rolagem (`overflow`) ou altura de artigo.

O `scripts/lint.sh` confere estas regras (cabeçalho, evidência em regra nova, regra sem domínio, seletor proibido, `:style()` estético, duplicata e domínio protegido).

## Quando uma regra sai

- Falso positivo confirmado.
- Seletor morto por 30 dias.
- Pedido legítimo do site, com evidência de que a regra quebra uma função essencial.

## Domínios de golpe

Exigem pelo menos uma fonte verificável (por exemplo, a lista "Evite esses Sites" do Procon-SP ou feeds públicos de phishing) e checagem de resolução DNS antes de entrar em `src/network/scams.txt`.

## Regras herdadas

As regras migradas do `filters.txt` anterior não têm comentário de evidência, e a política só passa a exigi-lo para regras novas. Algumas dessas regras herdadas tocam o que esta política protege ou são amplas demais; elas estão listadas em `docs/OPEN-QUESTIONS.md` até serem verificadas.

## Triagem

Meta de resposta às issues: 72 horas.
