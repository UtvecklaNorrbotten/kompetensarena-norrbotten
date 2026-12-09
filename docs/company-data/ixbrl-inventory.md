# Inventering av faktiskt använda iXBRL-begrepp

Inventeringen räknar förekomst per expanderat taxonominamn (namespace och
lokalt begrepp), även för äldre versioner, okända begrepp, dolda fakta och
upprepade notrader. Den exporterar varken text- eller siffervärden. Ett
begrepp kan räknas flera gånger i fakta men endast en gång per dokument
och per rapportpaket. Olika taxonomiversioner är skilda begrepp i JSON.

- `packages` anger antalet rapportpaket med minst en tagg för begreppet.
  Nämnaren är `report_packages`, inklusive oläsbara eller otaggade paket.
- `period_end_non_nil_packages` räknar paket med minst en icke-nil-tagg med
  matchande slutdag. Detta mått inkluderar koncern- och dimensionskontexter
  och visar att taggen finns. Det verifierar inget ekonomiskt värde.
- `financial_document_packages` räknar taggar i dokument som innehåller minst
  ett svenskt standardbegrepp för tillgångar, eget kapital eller årets resultat
  vid rapportpaketets slutdag. Nämnaren är
  `packages_with_identified_financial_document`. Klassificeringen kan missa
  ovanliga taxonomier och dokument med saknade standardtaggar.
- `nil_facts` gäller uttryckligt XML-nil. Frånvaro av en tagg och en tagg med
  värdet noll hanteras var för sig. Samma företag kan ha flera rapportpaket
  i nationella historiska arkiv.

## Källprov 2026-12-09

[Arkiv och SHA256](ixbrl-inventory-2026-12-09.json) samt [förekomst per begrepp](ixbrl-inventory-2026-12-09.csv)
redovisar källor och förekomst för varje exakt namn. Arkiven
valdes efter begränsad storlek och spridning över publiceringsåren 2020–2026.
De utgör varken ett slumpmässigt rikstäckande urval eller en regional
täckningsmätning.

| Mått | Antal |
| --- | ---: |
| Rapportpaket | 1 483 |
| Paket med minst en iXBRL-tagg | 1 474 |
| Paket med identifierat finansiellt dokument | 1 470 |
| Läsbara dokument med iXBRL-taggar | 1 559 |
| Oläsbara HTML/XHTML-handlingar | 9 |
| Observerade kombinationer av namespace och begrepp | 1 132 |
| Olika lokala begreppsnamn | 686 |

Exempel på observerade taggar i de 1 470 identifierade finansiella paketen:
resultat efter finansiella poster 1 467, kortfristiga skulder 1 192,
personalkostnader 614, förslag till utdelning 521 och långfristiga skulder 330.
Det fanns 11 paket med tuple för närmaste moderföretag, 19 med taggad
kapitalandel i koncernföretag och 9 med taggad rösträttsandel. Förekomst
är ett underlag för validering av varje begrepp och varje faktisk notrad.

## Hela det sparade regionala bulkbeståndet vid körstart

Körningen 9 december 2026 verifierade SHA-256 för samtliga **10 368 sparade
senaste bulkpaket** i det valda AFR-uttaget. Den hittade 2 073 kombinationer
av taxonomiversion och begrepp, motsvarande 1 176 olika lokala begreppsnamn.
Rapportpaketen innehöll 12 600 HTML-handlingar, varav två var oläsbara.
10 366 paket hade minst en iXBRL-tagg.

| Juridisk persons ekonomi | Paket med tolkat värde | Andel av parsergodkända paket |
| --- | ---: | ---: |
| Resultat efter finansiella poster | 10 065 | 98,9 % |
| Kortfristiga skulder | 9 769 | 96,0 % |
| Personalkostnader | 7 093 | 69,7 % |
| Långfristiga skulder | 4 723 | 46,4 % |
| Föreslagen utdelning | 4 458 | 43,8 % |

Nämnaren är 10 180 paket som kunde tolkas strikt med `bv-ixbrl-4`. För
koncernnoterna gav 230 paket ett rapporterat innehav i koncernföretag, 134
ett närmaste moderföretag, 75 ett moderföretag med uttrycklig typ, 41 ett
moderföretag i den största koncernen och 11 ett moderföretag utan
specificerad typ. 91 paket gav en användbar kapitalandel och 56 en användbar
rösträttsandel. Mängderna överlappar. Det fanns inga värden som passerade
parserns krav på uttrycklig koncerndimension för koncernekonomi i detta
uttag. Koncernvärden ersätter inte företagets uppgifter.

AFR-uttaget avser källdatum 8 december. Vid körstart hade 37 276 av 47 935
enheter ingen kandidat och ytterligare 291 kandidater saknade sparat paket.
Dessa grupper ingår inte i parserns nämnare. Beståndet frystes före
återstarten som kom upp i 10 470 strikt importerade bokslut. Äldre rapportår,
API-supplement och övriga rikstäckande arkiv ligger utanför denna mätning.

[Katalog över begrepp och täckningstal](ixbrl-regional-2026-12-09.csv) ·
[Körningsmetadata och SHA-256](ixbrl-regional-2026-12-09.json) ·
[Genomförd Actions-körning](https://github.com/UtvecklaNorrbotten/kompetensarena-norrbotten/actions/runs/48271263600).

## Körning

Från repots rot, med `PYTHONPATH=scripts`:

```sh
python -m company_accounts.inventory --archive arsredovisningar/2026/45_5.zip
```

`--local-archive` tar redan nedladdade, oförändrade källarkiv. Använd
`--production-bulk` via den befintliga kontrollens manuella Actions-trigger
efter att det skyddade ETL-gränssnittet har synkats. Den läser den kompletta
uppsättningen lagrade **senaste bulkkandidater i aktuellt AFR-urval**, inklusive
lagrade karantänpaket. Den kontrollerar att urval och referenser är desamma
före och efter körningen. Den räknar bolag utan kandidat och kandidater utan
lagrat paket separat. Den läser inte API-supplement eller historiska paket
utanför kandidatuppsättningen.

Vid källfel avbryts produktionskörningen utan en färdig resultatfil. Actions
publicerar enbart JSON med ackumulerade mått. Paket, företagsidentifierare
och signerade länkar stannar i det skyddade flödet. Den delade resultatfilen
visar svenska standardbegrepp i klartext. Övriga begrepp har varsitt digitalt
fingeravtryck med separata förekomsttal, eftersom anpassade taggar kan innehålla
uppgifter om det enskilda företaget.

Bolagsverkets katalog den 9 december innehöll 1 489 arkiv om totalt
138 147 739 914 byte. Ett fullständigt historiskt, rikstäckande uttag
kan delas upp per arkiv och räknas med samma metod. Källprovet omfattar
samtliga iXBRL-begrepp i de angivna tio arkiven.

## Reservväg för skyddade dokument

GitHub-körningarna 48269634392 och 48270148495 stannade 2026-12-09 när en
signerad privat dokumentadress inte kunde läsas från körningsmiljön. Den
ordinarie bokslutsimporten registrerade HTTP 403 vid läsningen. Vid HTTP 403
eller 404 kan inläsaren därför hämta samma paket från den oförändrade
officiella ZIP-källan, med arkivets ETag och samma SHA256 som det sparade
paketet. Saknad eller ändrad källa ger ett synligt fel. Reservvägen tillför
ingen ny åtkomst till privat lagring eller skyddade uppgifter.

Körning 48271092802 gick vidare från läsningen men fick samma HTTP 403 vid
laddning av en tidigare osparad ZIP via signerad uppladdningsadress.
Ordinarie import kan vid det källfelet lämna paketet via befintligt
ETL-bearergränssnitt till samma privata bucket. Servern verifierar storlek
och innehållshash före uppladdningen. Lagringen använder samma innehållsadress
utan överskrivning. Bokslutsimporten verifierar paketet på nytt före lagring
av de extraherade raderna.
