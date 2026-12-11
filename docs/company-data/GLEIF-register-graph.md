# Bredare registermatchning och rapporterade dotterlänkar i GLEIF

Importen söker fortfarande efter exakt organisationsnummer i svensk
jurisdiktion. Följande registerkoder godtas efter kontroll mot GLEIF:s
officiella registerkodlista och faktiska API-poster.

| Register | Kod | Poster i GLEIF med svensk jurisdiktion | Giltig svensk organisationsnummerform |
| --- | --- | ---: | ---: |
| Bolagsverket | RA000544 | 112 549 | Oförändrad basregel |
| SCB | RA000545 | 164 | 133 |
| Skatteverket | RA000546 | 8 260 | 7 618 |
| Finansinspektionen | RA000547 | 285 | 17 |
| Länsstyrelsernas stiftelsedatabas | RA000735 | 434 | 434 |

Kontrollerat mot Golden Copy den 9 december 2026 kl. 01.00 svensk tid.
Kolumnen längst till höger räknar källposter med rätt längd, tredje siffra och
kontrollsiffra, före koppling till AFR. Samma enhet kan ha flera poster.
I tre verifierade uppslag per tillkommande kod gav exakta organisationsnummer
tolv entydiga träffar. RA999999 identifierar inget verifierat register och
de 527 kontrollerade svenska posterna hade tomt registrerings-ID. Urvalsresultat
från GLEIF är inte en skattning av regional täckning. Ingen namnmatchning körs.

## Uppmätt utökning för Norrbotten

Den 9 december 2026 kontrollerades 8 192 olika svenska organisationsnummer
med minst en giltig LEI-post från de fyra nya registren mot ett och samma
skyddade AFR-urval. Exakt 125 fanns i urvalet. Samtliga hade en entydig LEI i
de nya registren och hade tidigare status `not_found` med Bolagsverkets
registerkod. Inga tidigare matchningar blev tvetydiga i detta jämförelseuttag.

Produktionskontrollen med den gamla regeln hade 1 768 entydiga träffar av
26 320 juridiska enheter (6,72 %) och 204 enheter med minst en rapporterad
moderrelation. De 125 nya träffarna är mätta mot samma urval och gamla
identitetsposter. En förnyad körning av hela GLEIF-flödet kan ge ett annat
slutantal om källan eller AFR-urvalet ändras. Jämförelseuttaget ändrade
inga matchningar i produktion.

## Inkommande direkta konsolideringslänkar

För varje entydigt matchat bolag söks även direkta barn i samma verifierade
globala Golden Copy som de utgående moderlänkarna. Metoden verifierar hela
barnets direktrelation, inklusive konkurrerande moderbolag och rapporterade
undantag, innan ett barn får ingå. Inaktiva eller borttagna länkar och riktiga
relationsperioder som har löpt ut eller ännu inte börjat ger ingen aktuell
länk. GLEIF kan fortfarande redovisa färre företag än koncernen faktiskt har.

Tolkningen sparar källraderna under `direct_children` i den befintliga skyddade
relationsposten. Filhash, release och observationstid återanvänds. Redovisat
barnantal beskriver den hämtade källreleasen. Vid över 100 kandidater markeras
`limit_exceeded` utan en skenbart komplett lista. Direktlänkarna kan omfatta
juridiska enheter utanför AFR-urvalet. De anger ingen ägarandel.

Verkligt källprov i samma release gav 7 kontrollerade direkta barn för AB
Volvo, 5 för LKAB, 6 för SSAB och 0 för Boliden AB enligt det strikta filtret.
RR-filen hade 494 947 rader och REPEX-filen 6 535 113. Båda listorna lästes
och kontrollerades i sin helhet mot manifestet. Ingen av de sju primära
pilotidentiteterna för Stockhult Group, SLP och Niehku/Polarexpressen fick
en exakt träff med den utökade regeln.

## Införande

Migration `0061_company_gleif_registry_match.sql` ersätter endast
valideringsfunktionen för GLEIF-skrivningar. Funktionen verifierades lokalt
mot Postgres med fem godkända registerkoder och tre avvisade format/register.
Kör migrationen före den uppdaterade
importen. Tidigare matchningar, tabellstruktur, rollbehörigheter och
relationshistorik bevaras. Importen ger varje identitets- och relationskontroll
en versionsmarkör som utlöser en ny kontroll när regeln ändras. Kontrollera
sedan den regionala matchningen och andelen med moderrelation via
`company_gleif_coverage()`.

[Kodlista och registerbeskrivningar hos GLEIF](https://www.gleif.org/en/lei-data/code-lists/gleif-registration-authorities-list) ·
[Golden Copy hos GLEIF](https://www.gleif.org/en/lei-data/gleif-golden-copy/download-the-golden-copy).
