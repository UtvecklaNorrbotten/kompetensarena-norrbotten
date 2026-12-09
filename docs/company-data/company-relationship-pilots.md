# Pilotfall för företagsrelationer och gemensamma kontaktuppgifter

Källorna kontrollerades den 9 december 2026. Rapportperiod, observationstid
och tidpunkt för ett förvärv är olika uppgifter. Copilots exempel användes för
att välja bolag och kontrollera hypoteserna.

## Vad källorna visar

| Fall | Verifiering | Begränsning |
| --- | --- | --- |
| Släp och Lastbilspåbyggnader i Övertorneå AB och fastighetsbolaget | Två årsredovisningar per 2025-08-31 visar dåvarande koncern. Rörelsebolaget rapporterade 100 % av kapitalet i fastighetsbolaget. AFR bekräftar gemensam företagsadress vid profilens källuttag 2026-11-13. De användbara rolladresserna i AFR var olika. | Arbonas Q3-rapport redovisar september 2026 som förvärvsmånad för båda bolagen och 100 % av vardera. Rörelsebolagets förvärv offentliggjordes genom Tranova Group AB. Fastighetsbolaget redovisades under Merbona Invest. |
| Stockhult Group AB, Stockhult Timber AB, Stockhult Glommers Timber AB och Stockhult Rolfs Såg AB | Företagets webbplats identifierar verksamheterna i Glommersträsk och Kalix under Stockhult. SVT:s rapportering den 23 september 2026 placerar båda sågverken i Stockhult Group. En aktuell sekundärkälla pekar på Stockhult Timber AB som direkt moderbolag till de två sågverksbolagen. | Ingen av de två skyddade bulkrapporterna för sågverken för 2022-08-31 ger en taggad relation till Stockhult. Bulk- och API-kontrollerna fann ingen digital rapport för Stockhult Group AB eller Stockhult Timber AB. Detaljerad juridisk struktur och ägarandelar behöver en ny primär rapport. |
| Niehku Adventure AB och Aktiebolaget Polarexpressen | AB Polarexpressen Holdings årsredovisning per 2022-12-31 anger sitt helägda dotterbolag Aktiebolaget Polarexpressen och uppger att Niehku Adventure AB hyr hotellet som dotterbolaget utvecklat. Innehavet i Polarexpressen är också strukturerat taggat, medan helägandet och hyresrelationen står i text. Projektets arkitekt bekräftar Polarexpressen som beställare. | Hyres- och projektkopplingen är belagd för rapport-/projektperioden. Underlaget ger ingen verifierad koncernrelation mellan Niehku Adventure AB och Polarexpressen. Ingen gemensam rolladress kunde prövas med två användbara AFR-värden. |

- SLP: [källarkiv och dokumenthashar](ixbrl-extended-facts.md) · [Arbona, Q3 2026](https://www.mfn.se/beq/a/arbona/arbona-ab-publ-publicerar-kvartalsuppdatering-q3-2026-8f79df75.iframe) · [besked om Tranovas förvärv](https://mfn.se/all/a/arbona/arbonas-dotterbolag-tranova-group-ab-forvarvar-slp-i-overtornea-e72dd19f).
- Stockhult: [Stockhults beskrivning](https://www.stockhult.com/om-oss) · [SVT](https://www.svt.se/nyheter/lokalt/norrbotten/sagverket-i-glommerstrask-satsar-antalet-anstallda-fordubblas) · [sekundärkälla för Stockhult Timber AB](https://www.ratsit.se/5594412131-Stockhult_Timber_AB). De skyddade källdokumenten matchades mot [2023/12_1](https://vardefulla-datamangder.bolagsverket.se/arsredovisningar-bulkfiler/arsredovisningar/2023/12_1.zip) och [2023/12_3](https://vardefulla-datamangder.bolagsverket.se/arsredovisningar-bulkfiler/arsredovisningar/2023/12_3.zip) med bevarade paketkontrollsummor.
- Niehku/Polarexpressen: [Bolagsverkets arkiv 2023/26_7](https://vardefulla-datamangder.bolagsverket.se/arsredovisningar-bulkfiler/arsredovisningar/2023/26_7.zip), organisationsnummer 559029-8443, dokument-SHA256 `3a6748d04c7a0cbd9edbb842f309473fec314f901fc7a109401be1ec6454b45b` · [projektreferens hos Krook & Tjäder](https://www.krooktjader.se/projekt/niehku-mountain-villa).

## Kontaktuppgifter

`PYTHONPATH=scripts python -m company_accounts.contact_signals` tar en granskad
JSONL-ström som indata. Varje post kräver `org_number`, `kind`,
`value`, `verified_organization_contact`, `observed_on` och
`source_reference`. Fälttyperna är `business_address` (gata, postnummer och
land i `street`, `postcode`, `country`), `role_email`, `switchboard`
och `website`.

- En gatuadress måste avse en verifierad verksamhetslokal. Postnummer ingår i
  jämförelsen. C/o-adresser och postboxar tas bort.
- En e-postadress måste vara en verifierad funktionsbrevlåda på egen
  företagsdomän. Webbdomän och härledd e-postdomän jämförs på exakt värdnamn.
  Delad domän och delad e-postadress kan komma från samma uppgift.
- Telefonnummer får bara tas med efter kontroll att det är organisationens
  kontakt- eller växelnummer. Samma adress hos många bolag kan vara ett
  kontorshotell eller ombuds adress. Ett vanligt värde hos fler än 20 juridiska
  personer ger en gruppmarkering i statistiken och skapar inga bolagspar.
- Resultatet innehåller typ, bolagspar, källa och observationer per företag.
  Råa kontaktvärden kopieras inte till resultatet. Delad kontaktuppgift
  får aldrig typen koncern, ägarlänk eller personmatch. Bortfall och olika
  observationstidpunkter kan inte användas för att utesluta en koppling.

Pilotprovet läste befintliga, skyddade AFR-profiler från 2026-11-13.
Kontrollen begränsades till sex fördefinierade bolagspar och lämnade endast
träffstatus, bortfall och källdatum. Den reproducerade gemensam adress för SLP.
AFR:s profilinsamling bevarar post-/besöksadress, e-post och telefon. Den
verifierade profilen har inget eget webbplatsfält. E-postdomän kan användas
för en godkänd funktionsbrevlåda och företagens webbadresser kan valideras
separat. Pilotverktyget är fristående från databas- och publiceringsflöden.

## Täckning i befintliga AFR-profiler

En [skrivskyddad summering](afr-contact-coverage.sql) den 9 december omfattade
16 980 aktiebolag i det aktuella regionala urvalet, samtliga med AFR-profil.
1 501 bolag (8,8 %) hade en e-postadress som matchade det konservativa mönstret
för funktionsbrevlådor. Profildatumen sträckte sig från 13 november till
8 december 2026.

- 119 delade brevlådor gav 558 kandidatpar inom gränsen för vanligt värde.
- 122 delade e-postdomäner gav 561 kandidatpar inom samma gräns.
- En brevlåda och en domän återkom hos fler än 20 bolag och bildade inga
  kandidatpar i kontrollen.

Mönsterträffarna är automatiska och behöver bekräftas som verkliga
organisationskontakter före användning på bolagsnivå. Paren från brevlåda
och domän överlappar. Summeringen kördes på plats. Inga kontaktvärden,
identifierare eller bolagspar lämnade den skyddade miljön.

## Bolagsfunktionärer och personmatchning

I källprovet på 1 483 paket fanns taggar för för- och efternamn i
årsredovisningens underskrifter, fastställelseintyg och revisionsberättelser.
En kontroll av fördefinierade rollvärden gav minst en explicit roll som
styrelseledamot i 376 paket, VD i 153, styrelseordförande i 42 och
styrelsesuppleant i 12. Ytterligare 98 paket hade rollvärdet ordförande,
som måste tolkas mot handlingens typ. 125 paket innehöll minst ett rollvärde
utanför de fördefinierade kodvärdena. Grupperna kan överlappa. Taggade
revisorsnamn fanns i separata revisionshandlingar och i vissa påteckningar.
Inga namn eller personidentifierare lämnade källprovet.

En namngiven underskrift visar vem som undertecknat en viss handling.
Den kan missa andra funktionärer och kan skilja sig från registrerad
befattning. Revisorns roll och revisionsföretagets organisationsnummer
beskriver olika aktörer. Uppgifter om firmatecknare, verklig huvudman eller
fullständig aktuell styrelse kan inte härledas ur underskrifterna.

Regionens personuppgiftsansvarige behöver fastställa ändamål, rättslig grund
och nödvändighet innan utvecklingen går vidare till behandling av identifierbara
personer. Uppdraget att bedöma kompetensbehov följer av 5 § 2 lagen (2010:630).
En eventuell tillämpning av GDPR artikel 6.1 e behöver visa varför just
identifierbar personmatchning är nödvändig för den uppgiften. Bolagsrelationer
och aggregerade mått är mindre ingripande underlag som ingår i bedömningen.
Att öppen källdata är tillgänglig avgör varken lagringsrätt eller publiceringsrätt.
Bedöm dataminimering, information enligt artikel 14, gallring och åtkomst samt
om planerad systematisk samkörning kräver konsekvensbedömning enligt artikel 35.
Publicering av nätverk är en egen behandling att bedöma.

Fullständiga namn räcker inte för säker samkörning. Vid ett framtida,
rättsligt förankrat pilotprov behövs ett matchningsunderlag från en behörig
auktoritativ källa, verifierad identitet och rollperiod, källreferens per
observation och manuell hantering av tvetydiga fall. Om en auktoritativ
identifierare saknas lämnas posterna olänkade. Person- eller samordningsnummer
kräver en särskild prövning enligt 3 kap. 10 § dataskyddslagen, även om identifieraren
senare skulle ersättas med en pseudonym. Förstudien har inga personrelationer,
personnycklar eller nya personregister i drift.

- [IMY om rättslig grund](https://www.imy.se/verksamhet/dataskydd/det-har-galler-enligt-gdpr/rattslig-grund/) · [IMY om personnummer](https://www.imy.se/verksamhet/dataskydd/det-har-galler-enligt-gdpr/introduktion-till-gdpr/personuppgifter/personnummer/) · [IMY:s vägledning om konsekvensbedömning](https://www.imy.se/globalassets/dokument/vagledningar/en-praktisk-guide.pdf).

- [Lag (2010:630) om regionalt utvecklingsansvar](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/lag-2010630-om-regionalt-utvecklingsansvar_sfs-2010-630/) · [Dataskyddslagen (2018:218)](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/lag-2018218-med-kompletterande-bestammelser_sfs-2018-218/) · [Dataskyddsförordningen](https://eur-lex.europa.eu/legal-content/SV/TXT/?uri=CELEX%3A02016R0679-20160504).
