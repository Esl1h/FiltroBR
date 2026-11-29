# Inventário de regras (Fase 0)

Fonte: `filters.txt` no commit `8b06792` (idêntico a `filters`). Os números `L<n>` são linhas desse arquivo.
Este documento é um ponto de partida para a Fase 1, não uma decisão final: itens marcados `REVISAR` dependem do mantenedor.

## Resumo

- Linhas que não são comentário nem vazias: 258 (a README anuncia 148 regras em 31 domínios; o arquivo tem 258 em 66 domínios).
- ads: 61
- annoyances: 40
- paywall: 61
- network: 0
- personal: 89
- bug: 7
- Soma: 258 de 258.
- Linhas com `+js(user-*)`: 22 (15 de anti-paywall e 7 de redirect, 1 delas com espaço à esquerda).
- Linhas mistas, que precisam ser divididas: 2.
- Linhas marcadas `REVISAR`: 48.

A categoria `network` está vazia porque as 29 regras de rede do arquivo (`||...` e `@@||...`) são todas de anti-paywall e entram em `paywall`. Regras de rede de anúncios, trackers e golpes ainda não existem no repositório.

## Marcas

- `FRAGIL`: seletor frágil (hash, posição ou classe de estado)
- `GENERICA`: seletor ou regra ampla, risco de falso positivo
- `ESCOPO`: site fora do mercado brasileiro, decidir se entra
- `REVISAR`: precisa de decisão do mantenedor
- `MISTA`: linha mistura categorias, dividir na Fase 1
- `DUP`: duplicata exata
- `REDUNDANTE`: coberta por outra regra
- `USER_JS`: usa +js(user-*)

## ads (61)

Anúncios, vão para src/ads ou src/network.

- L12 [ESCOPO] `ultimate-guitar.com##.SiteWidePermanentBlock`
- L13 [ESCOPO FRAGIL] `ultimate-guitar.com##[class^="APx"]` prefixo de classe que parece hash.
- L14 [ESCOPO FRAGIL] `ultimate-guitar.com##[class^="j6n"]` prefixo de classe que parece hash.
- L15 [ESCOPO FRAGIL] `ultimate-guitar.com##[class^="Es6Zq"][class^="ipj9n"]` prefixo de classe que parece hash.
- L22 [ESCOPO] `theoldreader.com###tor-ad-wrapper`
- L23 [ESCOPO] `theoldreader.com##.banner-inner`
- L24 [ESCOPO] `theoldreader.com###in-feed-ad`
- L25 [ESCOPO] `theoldreader.com###tor-in-feed-ad-container`
- L26 [ESCOPO] `theoldreader.com###banner_container`
- L27 [ESCOPO] `theoldreader.com##[id^="in-feed-ad-container"]`
- L32 [ESCOPO FRAGIL] `www.wikiwand.com##[class*="wrapper_wrapper__"]:is([class*="wrapper_side__"], [class*="wrapper_atf__"], [cla...` slots side/atf/incontent/ob.
- L37 [ESCOPO FRAGIL REVISAR] `www.wikiwand.com###ww-content > div.wrapper_wrapper__jj00U.wrapper_box__eMVrW:nth-of-type(1), #ww-content >...` bloco de topo por posição; histórico diz 'block wikiwand ads'.
- L38 [ESCOPO FRAGIL REVISAR] `www.wikiwand.com##section.section_wrapper__8dcj4.top-section:nth-of-type(2) > .wrapper_wrapper__jj00U.wrapp...` bloco de topo por posição; histórico diz 'block wikiwand ads'.
- L79 [ESCOPO FRAGIL REVISAR] `www.wikiwand.com##._actions_gly3d_3` classe só de hash, propósito não verificado.
- L80 [ESCOPO FRAGIL REVISAR] `www.wikiwand.com##._container_1hvza_1` classe só de hash, propósito não verificado.
- L81 [ESCOPO FRAGIL REVISAR] `www.wikiwand.com##._container_zkb23_1` classe só de hash, propósito não verificado.
- L90 `motor1.uol.com.br,insideevs.uol.com.br##.m1-basic-wrapper.m1-ads-placeholder > .m1-ads-placeholder-grid`
- L92 `motor1.uol.com.br##[id*="_M1_br_DMPU_dmpu_first_"], [id*="_M1_br_DMPU_dmpu_1_"]`
- L100 `www.webmotors.com.br###ad-search-result-05`
- L106 `quatrorodas.abril.com.br##.ads.after-text.noreadme-audima`
- L107 [REVISAR] `quatrorodas.abril.com.br###anchorToggle` provável âncora publicitária fixa, não verificado.
- L144 `www.gazetadopovo.com.br##[class^="adsFooter-module-scss-module__"], [class^="AdsFooter-module-scss-module__"]`
- L145 `www.gazetadopovo.com.br##[class^="adMobile-module-scss-module__"]`
- L146 `www.gazetadopovo.com.br##[class^="topBannerAd-module-scss-module__"]`
- L147 `www.gazetadopovo.com.br##[class^="AdBanner-module-scss-module__"]`
- L148 `www.gazetadopovo.com.br##[id^="position_"]`
- L150 `www.gazetadopovo.com.br##[class^="homeAdSlot-module-scss-module__"]`
- L152 `www.gazetadopovo.com.br##[class^="adBanner-module-scss-module__"]`
- L153 `www.gazetadopovo.com.br##[id^="d-pos-"]`
- L154 `www.gazetadopovo.com.br##[class^="outbrain-module-scss-module__"]` widget Outbrain.
- L156 `www.gazetadopovo.com.br##[class^="adSidebar-module-scss-module__"]`
- L157 `www.gazetadopovo.com.br##[class^="adDesktop-module-scss-module__"]`
- L159 `www.gazetadopovo.com.br##[class^="tudoSobreTagLayout-module-scss-module__"][class$="__publicidade"]`
- L161 `www.gazetadopovo.com.br###native` anúncios nativos.
- L167 [FRAGIL REVISAR] `noticias.uol.com.br##.ZWlWrZbx > div.AOibiaBt:nth-of-type(1)` classes só de hash.
- L168 `www.uol.com.br##.cardAd[class*="cardAd--"][class*="showLabel"]`
- L169 `www.uol.com.br###uol-play-1190-340-area-1`
- L170 `www.uol.com.br##.cardProducts.advertisementArea--showLabel`
- L171 `www.uol.com.br###esporte-e-negocios-1190-390-area-1`
- L172 `www.uol.com.br###vitrine-shopping-uol`
- L173 `www.uol.com.br###produtos-7-mods-1190-300-area-1`
- L174 [FRAGIL] `www.uol.com.br###m9vmr52a` id só de hash.
- L175 [FRAGIL] `www.uol.com.br###m9vmr4zn3fe .cardAd` id só de hash.
- L183 [FRAGIL REVISAR] `www.uol.com.br###mfne933n` id só de hash, propósito não verificado.
- L194 `tecnoblog.net###sidebanner_single, #ad-side-small-1, #ad-side-small-2`
- L207 [REVISAR] `www.adrenaline.com.br##.adr-ps-official > div` propósito não verificado (adr-ps-official).
- L210 [FRAGIL] `www.adrenaline.com.br##.code-block.code-block-65 > div, .code-block.code-block-66 > div, .code-block.code-b...` blocos numerados do Ad Inserter.
- L214 [FRAGIL] `www.adrenaline.com.br##.section-videos-banner.d-none.d-lg-block.perfmatters-lazy.entered.pmloaded` inclui classes de estado do lazy load (entered, pmloaded).
- L217 `www.tudocelular.com##[src*="/new_files/ajax/bf_new.php"]` iframe de Black Friday.
- L218 [FRAGIL REVISAR] `www.tudocelular.com###main_container > div:nth-of-type(4)` div por posição, propósito não verificado.
- L230 [FRAGIL] `www.infomoney.com.br##.bg-wl-neutral-100.max-w-9xl.w-screen[class*="h-\["]` utilitárias Tailwind.
- L231 `www.infomoney.com.br###Native-1 .flex.gap-4, #Native-2 .flex.gap-4`
- L232 `www.infomoney.com.br###SUPER-1 > div, #SUPER-2 > div, #SUPER-3 > div`
- L235 `www.bloomberglinea.com.br##[id^="arcad-feature-"]`
- L239 [GENERICA REVISAR] `www.bloomberglinea.com.br##.p-2.block.video-size-320x180` vídeo 320x180, utilitárias Tailwind.
- L241 [FRAGIL REVISAR] `www.bloomberglinea.com.br###lazy_81337 .flex-chain .mb-4` id numérico.
- L244 `www.receiteria.com.br###banner-300x250-area`
- L245 [FRAGIL] `www.receiteria.com.br##div.adpost:nth-of-type(6)`
- L246 [FRAGIL REVISAR] `www.reclameaqui.com.br##.sc-nvfyvf-2.jlzgwY > div:nth-of-type(1) > div:nth-of-type(1)` styled-components com hash, propósito não verificado.
- L249 `www.moneytimes.com.br###ad-slot-inarticle-mobile_2`
- L250 [FRAGIL] `www.moneytimes.com.br##div.borderAD.borderAD-mobile:nth-of-type(9)`

## annoyances (40)

Modais, newsletter, banners de seguir/assinar, anti-adblock, vão para src/annoyances.

- L18 [ESCOPO REVISAR] `www.songsterr.com##[src*="/media/plus-showroom-panel-"]` painel de upsell Plus; pode ser autopromoção, que a política não bloqueia.
- L19 [ESCOPO FRAGIL REVISAR] `www.songsterr.com##.Cuqdk` classe só de hash, propósito não verificado.
- L30 [ESCOPO FRAGIL REVISAR] `www.wikiwand.com##[class^="intro_footer__"], [class^="intro_header__"], [class^="intro_content__"], [class^...` módulos intro_*, propósito não verificado.
- L31 [ESCOPO FRAGIL REVISAR] `www.wikiwand.com##[class^="extensions_wrapper__"]` provável promoção de extensão.
- L33 [ESCOPO FRAGIL] `www.wikiwand.com##[class*="minimized_wrapper__"].minimized-ai` popup de IA (commit 5d529c3).
- L45 [ESCOPO REVISAR] `pt.wikipedia.org##.cbnnr-main-container` banner de campanha ou doação; decidir se entra na lista.
- L46 [ESCOPO REVISAR] `en.wikipedia.org##.cbnnr-main-container` banner de campanha ou doação; decidir se entra na lista.
- L47 [ESCOPO REVISAR] `wikipedia.org##.frb-inline-main` banner de campanha ou doação; decidir se entra na lista.
- L48 [ESCOPO FRAGIL REVISAR] `pt.wikipedia.org###mwBA > div:nth-of-type(1)` id mw* é gerado por página, seletor provavelmente instável.
- L49 [ESCOPO REVISAR] `en.wikipedia.org###wle-br-banner` banner Wiki Loves Earth BR, efêmero.
- L97 `www.webmotors.com.br##.modal--content.modal--financing`
- L98 [GENERICA REVISAR] `www.webmotors.com.br##.overlay.overlay--active` esconde qualquer overlay/modal aberto, inclusive login e checkout.
- L99 [GENERICA REVISAR] `www.webmotors.com.br##.modal.modal--open` esconde qualquer overlay/modal aberto, inclusive login e checkout.
- L105 `quatrorodas.abril.com.br##[id^="abril_widget_assinatura-"]` widget de assinatura.
- L111 [REVISAR] `quatrorodas.abril.com.br##.noreadme-audima.mobile-assine-ticker__track > span:nth-of-type(1)` provável redundância com a linha 112 (elemento filho).
- L112 `quatrorodas.abril.com.br##.noreadme-audima.mobile-assine-ticker` ticker de assinatura.
- L113 `quatrorodas.abril.com.br##.google-preferred-source-btn` botão 'fonte preferida do Google'.
- L118 `quatrorodas.abril.com.br##.mobile-assine.hide-l.on > span` ticker de assinatura mobile.
- L121 [MISTA] `www.noticiasautomotivas.com.br##.ml-form-align-center, [id^="dsq-app"]` newsletter (ml-form); a parte dsq-app é comentário Disqus (personal).
- L123 `www.noticiasautomotivas.com.br##[href*="https://news.google.com/publications/CAAiEHMyvWNtUgpkaWzXJ7igMcYqFA...` banner de seguir no Google News.
- L155 `www.gazetadopovo.com.br##[class^="newsOnSmartphone-module-scss-module__"]` promoção 'notícias no smartphone'.
- L158 `www.gazetadopovo.com.br##[class^="widgetNewsChannel-module-scss-module__"]` widget de canal de notícias.
- L160 `www.gazetadopovo.com.br##[class^="ButtonWhatsAppNews-module-scss-module__"]` botão WhatsApp.
- L164 [REVISAR] `noticias.uol.com.br##[class^="canal-uol-video__"]` player de vídeo do canal UOL.
- L165 [FRAGIL GENERICA] `noticias.uol.com.br##[id^="yt--"]` [id^=yt--] pode pegar embeds legítimos.
- L185 `www.folha.uol.com.br###top-signup-close` banner de cadastro no topo.
- L186 `www.folha.uol.com.br###c-top-signup-inner` banner de cadastro no topo.
- L189 `www1.folha.uol.com.br###top-signup-close` banner de cadastro no topo (www1).
- L191 `www1.folha.uol.com.br###c-top-signup-inner` banner de cadastro no topo (www1).
- L195 `tecnoblog.net##.tb-single-tecnochat, .tb-newsletter, .tb_widget_yt` tecnochat, newsletter, widget do YouTube.
- L202 [FRAGIL REVISAR] `canaltech.com.br##.mt-6.flex.flex-col.rounded.bg-mglBlue300` classes utilitárias Tailwind, propósito provável: caixa promocional.
- L203 [FRAGIL REVISAR] `canaltech.com.br##.sticky.top-2 > .flex.flex-col.rounded.bg-mglBlue300.p-6.text-mglGray50.mt-4` classes utilitárias Tailwind, propósito provável: caixa promocional.
- L204 [FRAGIL] `canaltech.com.br##.mb-\[24px\].flex.flex-col.items-center.justify-between.gap-4.rounded-md.bg-white.p-4.tex...` banner do canal de WhatsApp.
- L208 `www.adrenaline.com.br##.barra-grupos.barra-grupos-azul` barra de grupos (WhatsApp/Telegram).
- L209 [FRAGIL] `www.adrenaline.com.br##div.barra-grupos:nth-of-type(6)` nth-of-type.
- L211 `www.adrenaline.com.br##.mc-newsletter-block` newsletter.
- L236 `www.bloomberglinea.com.br##[id^="offer_"]` ofertas de assinatura.
- L238 `www.bloomberglinea.com.br##.piano-newsletter, .piano-newsletter-container` newsletter Piano.
- L310 `revistagalileu.globo.com###detecta-adblock` anti-adblock da Galileu, não é paywall.
- L311 `revistagalileu.globo.com##body:style(overflow: initial !important;)` anti-adblock da Galileu, não é paywall.

## paywall (61)

Anti-paywall, vão para src/paywall (lista -paywall, opt-in).

- L162 [REVISAR] `www.gazetadopovo.com.br###pianoContentPrimary` container Piano; hoje está junto dos anúncios, vai para a lista paywall.
- L188 `www1.folha.uol.com.br###paywall-flutuante` paywall flutuante.
- L247 [REVISAR] `crusoe.com.br##.adwall-content` adwall do Crusoe, acompanha o cookie crs_subscriber.
- L248 [REVISAR] `crusoe.com.br###al-adwall-ui` adwall do Crusoe, acompanha o cookie crs_subscriber.
- L265 `||cdn.tinypass.com/api/tinypass.min.js^` rede.
- L266 `||api.tinypass.com^` rede.
- L267 `||dashboard.tinypass.com/xbuilder/experience/load*` rede.
- L268 `||correio-static.cworks.cloud/vendor/bower_components/paywall.js/paywall.js` rede.
- L269 `||paywall.folha.uol.com.br^` rede.
- L270 `@@||paywall.folha.uol.com.br/status.php^` exceção de rede.
- L271 `||static.folha.uol.com.br/paywall/*` rede.
- L272 `||static.infoglobo.com.br/paywall/register-piano/*/scripts/nova-tela-register.js` rede.
- L273 `||static.infoglobo.com.br/paywall/js/tiny.js` rede.
- L274 `||ogjs.infoglobo.com.br/*/js/controla-acesso-aux.js` rede.
- L275 [REVISAR] `||netdeal.com.br^` netdeal é plataforma de monetização; checar se vai para ads e se já existe upstream.
- L276 `||correio.rac.com.br/includes/js/novo_cp/fivewall.js*` rede.
- L277 `||fivewall.com.br^` rede.
- L278 [ESCOPO] `||nytimes.com/js/mtr.js` rede, site estrangeiro.
- L279 [ESCOPO] `||washingtonpost.com/wp-stat/pwapi/*` rede, site estrangeiro.
- L280 `||tm.jsuol.com.br/modules/content-gate.js` rede.
- L281 `||paywall.nsctotal.com.br/behaviors` rede.
- L282 [REVISAR] `||folhadelondrina.com.br/login.php*` bloqueia login.php; a política não bloqueia logins.
- L283 [ESCOPO] `||eltiempo.com/js/desktopArticle.js*` rede, El Tiempo (Colômbia).
- L284 [ESCOPO] `||haaretz.co.il/*/inter.js` rede, Haaretz/TheMarker (Israel).
- L285 [ESCOPO] `||themarker.com/*/inter.js` rede, Haaretz/TheMarker (Israel).
- L286 [GENERICA REVISAR] `||diarinho.com.br/wp-admin/admin-ajax.php` bloqueia o admin-ajax.php inteiro do site.
- L287 `||abril.com.br/wp-content/plugins/abril-plugins/abril-paywall/js/paywall.js*` rede.
- L288 `||exame.com/wp-content/themes/exame-new/js/pywll.js` rede.
- L289 `||prisa-el-pais-brasil-prod.cdn.arcpublishing.com/arc/subs/p.js` rede, El País Brasil.
- L290 [ESCOPO] `||prisa-el-pais-prod.cdn.arcpublishing.com/arc/subs/p.js` rede, El País (Espanha).
- L291 `||brasil.elpais.com/pf/resources/dist/js/article.js*` rede.
- L292 `||gauchazh.clicrbs.com.br/static/signwall.*.min.js` rede.
- L293 `||zephr.com/zephr-browser/*/zephr-browser.umd.js` rede.
- L296 `correiodopovo.com.br##[id^="pwm"] > div` correiodopovo.
- L297 `correiodopovo.com.br##[id^="pwm"] > iframe` correiodopovo.
- L298 `correiodopovo.com.br##body:style(overflow: initial !important;)` correiodopovo; :style funcional, destrava o scroll.
- L299 [ESCOPO] `foreignpolicy.com###paywall_bg` foreignpolicy.
- L300 [ESCOPO] `foreignpolicy.com##body:style(overflow: visible !important;)` foreignpolicy.
- L301 `em.com.br##.news-blocked` em.com.br.
- L302 `em.com.br##.news-blocked-no-scroll:style(overflow: auto !important; width: auto !important; position: unset...` em.com.br.
- L303 `em.com.br##div[itemprop="articleBody"]:style(height: auto !important;)` em.com.br.
- L304 [ESCOPO] `wired.com##.paywall-container-component` wired, forbes.
- L305 [ESCOPO] `forbes.com##.zephr-backdrop` wired, forbes.
- L306 [ESCOPO] `forbes.com##.zephr-generic-modal` wired, forbes.
- L307 [ESCOPO] `forbes.com##html:style(overflow: auto !important;)` wired, forbes.
- L308 `seudinheiro.com###premium-paywall` seudinheiro.
- L309 `seudinheiro.com##body:style(overflow: initial !important;)` seudinheiro.
- L314 [USER_JS] `crusoe.com.br##+js(user-antipaywall.js)` migrar para set-cookie (Fase 2).
- L315 [ESCOPO USER_JS] `economist.com##+js(user-antipaywall.js)` migrar para set-cookie (Fase 2).
- L316 [USER_JS] `folha.uol.com.br##+js(user-antipaywall.js)` migrar para rede ou json-prune-fetch-response (Fase 2).
- L317 [USER_JS] `estadao.com.br##+js(user-antipaywall.js)` migrar para set-constant (Fase 2).
- L318 [USER_JS] `abril.com.br##+js(user-antipaywall.js)` migrar para remove-class + cosmético (Fase 2).
- L319 [USER_JS] `correio24horas.com.br##+js(user-antipaywall.js)` migrar para cosmético + remove-class (Fase 2).
- L320 [ESCOPO USER_JS] `nytimes.com##+js(user-antipaywall.js)` migrar para remove-cookie (Fase 2).
- L321 [ESCOPO USER_JS] `bloomberg.com##+js(user-antipaywall.js)` migrar para set-local-storage-item (Fase 2).
- L322 [USER_JS] `diariodaregiao.com.br##+js(user-antipaywall.js)` migrar para cosmético + remove-class (Fase 2).
- L323 [USER_JS] `diariopopular.com.br##+js(user-antipaywall.js)` migrar para remove-cookie (Fase 2).
- L325 [ESCOPO USER_JS] `newsweek.pl##+js(user-antipaywall.js)` migrar para cosmético + remove-class (Fase 2).
- L326 [ESCOPO USER_JS] `forbes.pl##+js(user-antipaywall.js)` migrar para cosmético + remove-class (Fase 2).
- L327 [ESCOPO USER_JS] `observador.pt##+js(user-antipaywall.js)` migrar para cosmético + remove-class (Fase 2).
- L328 [ESCOPO USER_JS] `technologyreview.com##+js(user-antipaywall.js)` migrar para remove-cookie + cosmético (Fase 2).

## network (0)

Regras de rede de anúncios/trackers/golpes; o repo atual não tem nenhuma fora do anti-paywall.

Nenhuma regra.

## personal (89)

Preferência pessoal, saem do main e vão para archive/personal.

- L34 [FRAGIL] `www.wikiwand.com##[class^="navbar_actions__"]` esconde navegação ou rodapé do Wikiwand.
- L35 [FRAGIL] `www.wikiwand.com##.wrapper_wrapper__jj00U.wrapper_footer__XQqx4, .wrapper_wrapper__jj00U.wrapper_footer__XQ...` esconde navegação ou rodapé do Wikiwand.
- L36 [FRAGIL] `www.wikiwand.com##.footer_wrapper__eMIDC` esconde navegação ou rodapé do Wikiwand.
- L39 `www.wikiwand.com##html:style(font-size: 18px !important;)` restyle tipográfico (:style).
- L40 `www.wikiwand.com##body:style(font-size: 0.95rem !important;)` restyle tipográfico (:style).
- L41 `www.wikiwand.com##h1, h2, h3, h4, h5, h6:style(font-size: 1.2rem !important;)` restyle tipográfico (:style).
- L42 `www.wikiwand.com##p, li, td, th:style(font-size: 0.9rem !important;)` restyle tipográfico (:style).
- L50 `wikipedia.org##.mw-page-header, .mw-footer, .mw-indicators, #siteSub, #jump-to-nav, .vector-page-toolbar-co...` esconde cabeçalho, rodapé, sidebar, TOC e ferramentas.
- L51 [FRAGIL] `pt.wikipedia.org##.mw-content-ltr.mw-parser-output > table.hp-kop:nth-of-type(1) > tbody > tr:nth-of-type(1...` esconde conteúdo da página principal da pt.wikipedia.
- L52 [FRAGIL] `pt.wikipedia.org##.mw-content-ltr.mw-parser-output > table.hp-kop:nth-of-type(1) > tbody > tr:nth-of-type(2...` esconde conteúdo da página principal da pt.wikipedia.
- L53 `pt.wikipedia.org###p-vector-user-menu-overflow > .vector-menu-content > .vector-menu-content-list` esconde menus de usuário, idioma e aparência.
- L54 `pt.wikipedia.org###vector-user-links-dropdown-checkbox` esconde menus de usuário, idioma e aparência.
- L55 `pt.wikipedia.org###vector-user-links-dropdown-label` esconde menus de usuário, idioma e aparência.
- L56 `pt.wikipedia.org###vector-appearance-dropdown-checkbox` esconde menus de usuário, idioma e aparência.
- L57 `pt.wikipedia.org###p-lang-btn-checkbox` esconde menus de usuário, idioma e aparência.
- L58 `pt.wikipedia.org###p-lang-btn-label` esconde menus de usuário, idioma e aparência.
- L59 `en.wikipedia.org###p-vector-user-menu-overflow > .vector-menu-content > .vector-menu-content-list` esconde menus de usuário, idioma e aparência.
- L60 `en.wikipedia.org###vector-appearance-dropdown-checkbox` esconde menus de usuário, idioma e aparência.
- L61 `en.wikipedia.org###vector-appearance-dropdown-label` esconde menus de usuário, idioma e aparência.
- L62 `en.wikipedia.org###p-lang-btn-checkbox` esconde menus de usuário, idioma e aparência.
- L63 `en.wikipedia.org###p-lang-btn-label` esconde menus de usuário, idioma e aparência.
- L64 `wikipedia.org##html:style(font-family: "Inter", "Segoe UI", "Helvetica Neue", sans-serif !important; font-s...` restyle tipográfico e de layout (:style).
- L65 `wikipedia.org##body:style(max-width: 1900px !important; margin: auto !important; padding: 10px !important; ...` restyle tipográfico e de layout (:style).
- L66 `wikipedia.org##.mw-body:style(background: #ffffff !important; border-radius: 4px !important; box-shadow: 0 ...` restyle tipográfico e de layout (:style).
- L67 `wikipedia.org##h1, h2, h3, h4, h5, h6:style(font-weight: 900 !important; margin-top: 1.5em !important; marg...` restyle tipográfico e de layout (:style).
- L68 `wikipedia.org##p, li:style(font-size: 0.95rem !important; margin-bottom: 0.75em !important;)` restyle tipográfico e de layout (:style).
- L69 `wikipedia.org##.mw-parser-output ul, .mw-parser-output ol:style(padding-left: 1.2em !important;)` restyle tipográfico e de layout (:style).
- L70 `wikipedia.org##table:style(border-collapse: collapse !important; width: 100% !important;)` restyle tipográfico e de layout (:style).
- L71 `wikipedia.org##th, td:style(border: 1px solid #ddd !important; padding: 4px !important; font-size: 0.9rem !...` restyle tipográfico e de layout (:style).
- L72 `wikipedia.org##img:style(border-radius: 8px !important; max-width: 100% !important;)` restyle tipográfico e de layout (:style).
- L73 `wikipedia.org##a:style(color: #1a73e8 !important; text-decoration: none !important;)` restyle tipográfico e de layout (:style).
- L74 `wikipedia.org##a:hover:style(text-decoration: underline !important;)` restyle tipográfico e de layout (:style).
- L75 `wikipedia.org##.box-More_citations_needed.plainlinks.metadata.ambox.ambox-content.ambox-Refimprove:style(ma...` restyle tipográfico e de layout (:style).
- L76 `wikipedia.org##.mw-footer-container` rodapé.
- L82 [FRAGIL] `www.wikiwand.com##.footer_content__dXp0w` rodapé do Wikiwand.
- L88 [REVISAR] `motor1.uol.com.br,insideevs.uol.com.br##.m1-newsfeed_sidebar-wrapper, .m1-newsfeed_sidebar` sidebar de newsfeed; pode conter anúncios.
- L89 `motor1.uol.com.br,insideevs.uol.com.br##.m1-top-comments__body` comentários.
- L91 [FRAGIL] `motor1.uol.com.br##.m1-basic-wrapper.m1-basic-wrapper-grad:nth-of-type(3) > .m1-newsfeed.m1-basic-wrapper-grid` bloco de newsfeed por posição.
- L93 [REVISAR] `motor1.uol.com.br##.item.sidebar.flex.flex-col.gap-spacing-md-lg` sidebar; pode conter anúncios.
- L94 [REVISAR] `motor1.uol.com.br###post_sidebar` sidebar; pode conter anúncios.
- L103 `quatrorodas.abril.com.br##.f-brands > .container` rodapé de marcas.
- L104 `quatrorodas.abril.com.br##.block.cinquenta-anos.light` autopromoção do site (50 anos).
- L108 `quatrorodas.abril.com.br##.top-share.noreadme-audima` barra de compartilhamento.
- L114 `quatrorodas.abril.com.br##.accessibility-buttons.noreadme-audima.has-google-btn` botões de acessibilidade; a política não bloqueia.
- L115 `quatrorodas.abril.com.br##.dropdown-resumo` dropdown de resumo.
- L116 `quatrorodas.abril.com.br###audima-iframe` player de leitura Audima (acessibilidade).
- L122 `www.noticiasautomotivas.com.br##.crunchify-social, .rmp-rating-widget` compartilhamento e avaliação.
- L124 `www.noticiasautomotivas.com.br##.cat-links` links de categoria.
- L125 `www.noticiasautomotivas.com.br##.na-auto-poll` enquete.
- L126 [FRAGIL REVISAR] `www.noticiasautomotivas.com.br##.entry-content > div:nth-of-type(2)` div por posição dentro do conteúdo, risco de esconder texto.
- L127 `www.noticiasautomotivas.com.br##.author-box` caixa do autor.
- L128 [FRAGIL REVISAR] `www.noticiasautomotivas.com.br##.inside-article > div:nth-of-type(3)` div por posição dentro do artigo, risco de esconder texto.
- L129 `www.noticiasautomotivas.com.br##.caixa-veja-tambem` caixa 'veja também' (links internos).
- L135 `www.car.blog.br,www.motorvicio.com##.about-author, .entry-tags, .blog-post-comments.comments-system-blogger` autor, tags e comentários.
- L136 `www.car.blog.br,www.motorvicio.com##[id^="PopularPosts"], [id^="BlogList"]` widgets de sidebar.
- L137 [GENERICA] `www.car.blog.br,www.motorvicio.com##[id^="Label"], [id^="BlogArchive"], [id^="HTML"], [id^="FeaturedPost"]` [id^=HTML] pode pegar qualquer widget HTML do Blogger.
- L138 `www.car.blog.br,www.motorvicio.com##.index-sidebar, #index-sidebar, #item-sidebar` sidebars.
- L149 [REVISAR] `www.gazetadopovo.com.br###header` #header é o cabeçalho (navegação); seletor proibido pela política.
- L151 [REVISAR] `www.gazetadopovo.com.br##[class^="postAside-module-scss-module__"]` postAside é um aside, pode não ser anúncio.
- L176 [FRAGIL] `www.uol.com.br##section.orderSections__section.section:nth-of-type(7), section.orderSections__section.secti...` esconde seções da home por posição (layout editorial).
- L177 [FRAGIL] `www.uol.com.br##section.orderSections__section.section:nth-of-type(5) > .container > div.row:nth-of-type(1)...` esconde seções da home por posição (layout editorial).
- L178 `www.uol.com.br##.cardTeams__headerCard.edgeToEdge--xs.cardTeams__animated.headerCard` card de times.
- L179 `www.uol.com.br##.blackBar` barra preta do topo.
- L180 `www.uol.com.br##.footer` rodapé.
- L181 [REVISAR] `www.uol.com.br##[class*="cardVideo__containerPlayer"], .cardVideo__header.cardVideo__live__header` cards de vídeo; pode ser autoplay.
- L184 [GENERICA REVISAR] `www.folha.uol.com.br##.col.col--md-2-5.col--lg-1-3.col-offset--lg-3-14` colunas de grid; layout.
- L187 [GENERICA REVISAR] `www.folha.uol.com.br##.col.col--md-1-5` .col.col--md-1-5 casa com qualquer coluna do grid.
- L196 [MISTA] `tecnoblog.net###comments-body, #fullbanner-container, #sidebar, #footer` comentários, sidebar e rodapé; #fullbanner-container é anúncio (ads).
- L197 `tecnoblog.net##.single-post-relateds.related-tecnocast` posts relacionados.
- L198 [GENERICA REVISAR] `tecnoblog.net##.grid8.single-components.default-layout > section` esconde todas as seções do layout padrão.
- L199 `tecnoblog.net##.team` seção da equipe.
- L212 [REVISAR] `www.adrenaline.com.br##.single-text-informative-content` caixa de conteúdo informativo, provavelmente editorial.
- L213 `www.adrenaline.com.br##.wrapper.single-text-main.section-comments` comentários.
- L219 `www.tudocelular.com###bottomnav` navegação inferior.
- L220 [REVISAR] `www.tudocelular.com##.big_notices.inline_block.inline_block_news` bloco de notícias, propósito não verificado.
- L224 [FRAGIL] `www.linkedin.com##._38107fe3._289e92b9.ad9b1055._31adabea._78537bca._851063bb.dcd29c5c._2dce6504 > .dfebbce...` classes só de hash.
- L225 [FRAGIL] `www.linkedin.com##._7e533709.d228a167._106edec8._6eefe3de._3f2d9db7._1bc4a9a0.eaf8f736._6cd76367.c38ce1cc._...` classes só de hash.
- L226 [FRAGIL] `www.linkedin.com##.fb921db8._0c74bc36.c38ce1cc._0281385e._19a0a3e2._89c5ce88.bbf7948c._98c4b229.eba9bbe3.a8...` classes só de hash.
- L227 [FRAGIL] `www.linkedin.com##.dfebbce0.e9d2dfe0.cc5a989e.f55385c8.cc52c39b._372ef5f2.b06de810._851063bb._6d4e21bf.e127...` classes só de hash.
- L237 `www.bloomberglinea.com.br##.ts-share-bar-custom.btw` barra de compartilhamento.
- L240 [GENERICA REVISAR] `www.bloomberglinea.com.br##.col-sm-12.col-md-xl-4` coluna de grid.
- L324 [USER_JS] `dgabc.com.br##+js(user-antipaywall.js)` exige trusted-set-local-storage-item; fica como regra pessoal (decisão do prompt).
- L331 [USER_JS] `wikipedia.org##+js(user-redirect-wikipedia.js)` redirect Wikipedia para Wikiwand; linha com espaço à esquerda (bug).
- L332 [USER_JS] `instagram.com##+js(user-redirect-instagram.js)` redirect para frontend alternativo.
- L333 [USER_JS] `imdb.com##+js(user-redirect-imdb.js)` redirect para frontend alternativo.
- L334 [USER_JS] `quora.com##+js(user-redirect-quora.js)` redirect para frontend alternativo.
- L335 [USER_JS] `youtube.com##+js(user-redirect-youtube.js)` redirect para frontend alternativo.
- L336 [USER_JS] `reddit.com##+js(user-redirect-reddit.js)` redirect para frontend alternativo.
- L337 [USER_JS] `tiktok.com##+js(user-redirect-tiktok.js)` redirect para frontend alternativo.

## bug (7)

Duplicatas e redundâncias, descartadas na Fase 1.

- L83 [DUP] `www.wikiwand.com##section.section_wrapper__8dcj4.top-section:nth-of-type(2) > .wrapper_wrapper__jj00U.wrapp...` idêntica à segunda parte da linha 38.
- L84 [DUP] `www.wikiwand.com##section.section_wrapper__8dcj4.top-section:nth-of-type(2) > .wrapper_wrapper__jj00U.wrapp...` idêntica à primeira parte da linha 38.
- L85 [DUP] `www.wikiwand.com###ww-content > div.wrapper_wrapper__jj00U.wrapper_box__eMVrW:nth-of-type(1)` idêntica à primeira parte da linha 37.
- L109 [DUP] `quatrorodas.abril.com.br##.top-share.noreadme-audima` duplicata exata da linha 108.
- L110 [DUP] `quatrorodas.abril.com.br##.top-share.noreadme-audima` duplicata exata da linha 108.
- L117 [REDUNDANTE] `quatrorodas.abril.com.br##.noreadme-audima.mobile-assine.hide-l.on > span` seletor da linha 118 já cobre este.
- L190 [REDUNDANTE] `www1.folha.uol.com.br###c-top-signup-inner > .container > div.flex.flex--center:nth-of-type(1)` filho do seletor da linha 191.

## Defeitos fora das regras

- L140: o comentário `! UOL.com.br` fica acima de regras da Gazeta do Povo; as regras de UOL só começam na L163.
- L130 a L132: comentário de aviso e duas regras `b:nth-of-type` desativadas (código morto, ficam de fora da migração).
- L251 a L253: três linhas em branco seguidas antes da seção anti-paywall.
- L2: a `Description` cita Wikipedia, Wikiwand, Ultimate Guitar e Songsterr; será reescrita no cabeçalho gerado.
- `README.md`: afirma compatibilidade com AdBlock Plus (`:style()`, `:is()` e `+js()` não funcionam no ABP), diz que o scriptlet da Wikipedia é habilitado ao assinar a lista (scriptlets customizados do Brave são locais ao navegador) e informa 148 regras em 31 domínios, quando o arquivo tem 258 linhas de regra em 66 domínios.
- `docs/README.adoc`: aponta para `filters` e para `refs/heads/main`, enquanto a README aponta para `filters.txt`.

## Outros arquivos

- `filters`: cópia idêntica de `filters.txt` (verificado com `cmp`); será removido na Fase 1 e `filters.txt` passa a ser gerado.
- `user-antipaywall.js`: fonte da migração da Fase 2; vai para `archive/personal` e sai do main quando a Fase 2 terminar.
- `user-redirect-*.js` (7 arquivos): pessoais, vão para `archive/personal`.
- `LICENSE` (CC0) e `LICENSE-MIT`: decisão de licença pendente em `docs/OPEN-QUESTIONS.md`.

## Decisões do mantenedor (2026-11-29)

- Sai do `main` tudo o que é `personal` e tudo o que tem a marca `ESCOPO`; isso vai para o repositório `Esl1h/dotfilters`.
- Itens `REVISAR` de `ads`, `annoyances` e `paywall` ficam até serem verificados. Os `personal` com `REVISAR` saem.
- As duas linhas mistas (L121 e L196) foram divididas: a parte de anúncio ou incômodo ficou em `src/`, a parte pessoal foi para o `dotfilters`.
- As 7 duplicatas e redundâncias da categoria `bug` foram descartadas (L83, L84, L85, L109, L110, L117, L190).

Resultado da migração da Fase 1:

- `src/`: 46 linhas de anúncios, 30 de incômodos e 42 de paywall (118 no total).
- `dotfilters`: 82 pessoais, 26 de sites fora do Brasil, 12 de paywall estrangeiro e 15 referências `+js(user-*)` (135 no total).
- 118 mais 135 mais 7 descartadas dá 260, que é 258 mais as 2 linhas divididas, contadas dos dois lados.
- Um script descartável conferiu que o conjunto de regras em `src/` e no `dotfilters` é exatamente o esperado a partir deste inventário.
