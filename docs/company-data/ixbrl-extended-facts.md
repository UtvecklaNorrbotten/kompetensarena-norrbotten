# Bokslutsvariabler och koncernnoter från iXBRL

Tolkningsversion `bv-ixbrl-4` använder det befintliga, skyddade fältet
`company_accounts.provenance._extensions`. Bokslutsperiod, observationsdatum,
käll-URL och dokument-/pakethash finns i samma bokslutsrad. Versionering och
omtolkning använder ordinarie kö och redan sparade paket. De sex befintliga
bokslutskolumnerna och de omsättningsbaserade arbetsställefördelningarna använder
fortsatt sina ursprungliga regler. Gruppvärden finns separat under
`financial.group` och kräver både deklarerad koncernredovisning och uttrycklig
koncerndimension. Saknade eller tvetydiga värden fylls inte på från andra perioder
eller valutor.

## Verifierade värden i källprovet

Nämnaren är 1 129 av de 1 483 paketen som godkändes av ordinarie strikta
bokslutsparser. 1 098 var K2 och 31 K3. Procentsatserna avser bara
de tio arkivens godkända paket.

| Tillkommande ekonomisk variabel för juridisk person | Paket med tolkat värde | Andel |
| --- | ---: | ---: |
| Resultat efter finansiella poster | 1 119 | 99,1 % |
| Kortfristiga skulder | 909 | 80,5 % |
| Personalkostnader | 431 | 38,2 % |
| Föreslagen utdelning | 428 | 37,9 % |
| Långfristiga skulder | 252 | 22,3 % |

Personalkostnader avser enbart den taggade totala posten. Den byggs inte
genom att summera lön, pension och sociala kostnader. Utdelningsposten avser
förslaget, inte utbetalning. Inget av provets godkända paket gav koncernvärden
i de uttryckliga koncernkontexter som stöds. Åtskillnaden verifieras med ett
syntetiskt regressionstest.

Version 3 och 4 jämfördes på samma 1 483 verkliga paket. De godkände samma
1 129 paket. För varje godkänt dokument hade de sex befintliga bokslutsfälten,
rapportperioden, valutan och de befintliga kvalitetsmarkeringarna samma värden.

Den ordinarie importen med befintlig tolkning slutförde omkörningen den
9 december 2026 efter reservvägarna för dokumentläsning och uppladdning.
Den verifierade 10 470 senaste bokslut, hade 0 väntande kandidater och 0
viktsummefel. [Produktionskörning](https://github.com/UtvecklaNorrbotten/kompetensarena-norrbotten/actions/runs/48272579183).

## Rapporterade relationer

- Fyra verifierade notstrukturer stöds: närmaste moderföretag, moderföretag
  med eventuell markerad typ, innehav i koncernföretag och dotterföretag.
  För moderföretag bevaras även den verifierade typen ”i största koncernen”
  separat. En rapporterad konsolideringsnivå blir ingen uppskattad ägarlänk.
- Ett motparts-ID kräver ett svenskt organisationsnummer med giltig
  kontrollsiffra i samma uttryckliga tuple. Identifierare för fysiska
  personer, namn, fritext och okända utländska identifierarformat utelämnas.
- Kapitalandel och rösträttsandel sparas separat som tal 0–1, med ursprunglig
  enhet och skala. Andelen måste vara taggad i samma tuple och avse samma
  bolags-/koncernscope. Motstridiga andelar utelämnas med kvalitetsmarkering.
  Innehavsandelar som bara anges i fritext kartläggs inte av denna parser.
- 24 paket gav minst ett innehav i koncernföretag, 11 gav närmaste
  moderföretag och 6 gav en not av den generella moderföretagstypen.
  15 paket gav en användbar kapitalandel och 8 en användbar rösträttsandel.
  Dessa mängder kan överlappa. Flera dokument med samma huvudsiffror men
  motstridiga utökningar ger markerat bortfall för den nya informationen.

## Verkligt stickprov utanför de tio arkiven

Släp och Lastbilspåbyggnader i Övertorneå AB:s rapport till 2025-08-31
anger 100 % av kapitalet i Släp och Lastbilpåbyggnader i Övertorneå Fastighets AB.
Fastighetsbolagets rapport för samma datum visar rörelsebolaget som moderbolag
och Arctic Engineering Holding AB som moderbolag i största koncernen.
Rörelsebolagets rapport anger Arctic Engineering Holding AB som moderbolag.
Det gäller rapportperioden. Arbonas offentliggjorda kvartalsuppdatering
redovisar förvärven av rörelse- och fastighetsbolaget i september 2026.

- Rörelsebolaget: [Bolagsverkets arkiv](https://vardefulla-datamangder.bolagsverket.se/arsredovisningar-bulkfiler/arsredovisningar/2026/05_1.zip),
  dokument-SHA256 `fdd0f84e5dd564ee94f17889ba59e2f06f98fe218256527b91dd0e7d7ffd92f1`.
- Fastighetsbolaget: [Bolagsverkets arkiv](https://vardefulla-datamangder.bolagsverket.se/arsredovisningar-bulkfiler/arsredovisningar/2026/05_2.zip),
  dokument-SHA256 `a954db6935bf53c58ef47289a3867fb9c6ab286e923905736fb67347f000299b`.
- [Arbona, kvartalsuppdatering Q3 2026](https://www.mfn.se/beq/a/arbona/arbona-ab-publ-publicerar-kvartalsuppdatering-q3-2026-8f79df75.iframe).
