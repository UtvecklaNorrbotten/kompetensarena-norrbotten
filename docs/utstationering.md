# Utstationering

[Arbetsmiljöverkets söktjänst](https://www.av.se/arbetsmiljoarbete-och-inspektioner/e-tjanster-och-blanketter/sok-utstationering/) visar pågående anmälningar. [Luleås lösning](https://github.com/Lulea-statistik/Statistik-utstationering) låg till grund för metodjämförelsen.

GitHub Actions startar dagligen 05.35 UTC. Vi läser kommuner och branscher i formuläret, skickar POST med SelectedHitsPerPage=1000 per kommun och följer nästa-länkar med GET även om svaret innehåller färre rader. Sidstorleken påverkar endast grunduppgifterna. Taket för detaljhämtning är separat. collect(doc, code, "GET") testar den äldre frågesträngen. Den 17 december 2026 gav båda samma ID-mängd i Boden, Luleå, Arjeplog och Arvidsjaur efter omhämtning. Vid sidbyte i Luleå återkom ett ID och ett annat saknades. Dubbletter utlöser därför omhämtning. Om försöken tar slut stoppas körningen. Ändringar under hämtningen kan fortfarande ge bortfall.

Varje detalj-ID representerar en visad post som kan omfatta många arbetstagare. Stabilitet över tid är inte säkerställd. Samma arbetstagare kan ingå i flera poster. Försvunna poster är inte bekräftade avslut.

Upp till 3 000 detaljsidor hämtas per körning. Detaljer återanvänds endast för samma post-ID med oförändrad kommun, arbetsgivarnamn, adress och antal. Enbart ändrad bransch upptäcks först vid ny detaljkontroll. Flera branscher kan förekomma inom samma post. Nya och ändrade prioriteras före omkontroll efter sju dagar. Norrbotten prioriteras bland nya poster. Saknade eller ej kontrollerade värden ingår i Okänt. Land avser arbetsgivaren. Branschen är tjänstens tvåsiffriga kod. Kod 00 är okänd och räknas bara när summan inklusive 00 stämmer. Om specificerade koder ensamma balanserar används de. Annars bokförs hela posten som okänd. Ingen yrkeskod härleds från bransch. Täckningen kan ändras under uppstart.

## Lagring

Lovable Cloud lagrar en dagsbild per svenskt kalenderdatum i public.av_postings. Tabellen har RLS och nekar anon och authenticated åtkomst. Den skyddade ETL-rutten /api/public/jobs/company-data använder action=av-postings. Efter en lyckad uppladdning rensas dagar äldre än 90-dagarsfönstret. Ett längre körstopp kan fördröja gallringen. Insamlingen läser tillbaka och jämför hela dagsbilden innan månadsfilen sparas.

Nyckeln i rows är Arbetsmiljöverkets detalj-ID. employer och place sparas i klartext. registration är registreringsnumret som text och labels innehåller tjänsternas branschbenämningar per kod. Dessa fält samt land kommer från detaljsidan och kan saknas innan den kontrollerats. Kombinationen av registreringsland och nummer behöver granskas innan unika företag räknas. Tillfälliga dagsfiler och cache i GitHub används inte längre. Äldre artefakter från före övergången innehåller bara tidigare hashade identifierare samt övriga statistikfält.

data/utstationering/ÅÅÅÅ-MM.json innehåller löpande månadssummor för 00, län och kommuner. Bara en observation per svenskt datum ingår. Git sparar tidigare versioner av månadssummorna.

Persondagar är summan av rapporterade dagsantal. Medel, min och max gäller observerade dagar. Missade dagar utelämnas. Bransch, land och yrke summeras var för sig i persondagar. Dela med dagar för dagsmedel. Adresser, arbetsgivarnamn och poster med suffix _summa summerar dagliga antal. Namn och adress är ungefärliga mått på arbetsgivare och arbetsplatser.

## Jämförelse med registeruttag

Kör lokalt utanför repot i en miljö godkänd för individdata. Ladda aldrig upp registret eller individuppgifter till GitHub. Använd ett behörigt uttag av dagsbilden för rätt datum. För jämförelsen räcker en JSON med date och rows, där varje post bara behöver geo och n. Använd löpnummer som nycklar vid export. Förbered semikolonseparerad UTF-8 med en rad per utstationering och arbetstagare. Behåll identifierare som text. Utelämna namn.

Obligatoriska kolumner är arbetstagar_id, start och slut (ÅÅÅÅ-MM-DD). För geografiskt urval krävs kommun med fyrsiffrig arbetskommunkod. Valfria kolumner är arbetsgivar_id, land, sni och yrkeskod. Kontrollera landets betydelse, SNI-version och yrkeskodernas kvalitet före jämförelse. Förväxla inte arbetsgivarens SNI med tjänstens bransch.

Exempel på lokal körning för Norrbotten

    python jamfor_utstationering.py register.csv latest.json --geo 25

Utan urval krävs ett rikstäckande register. Start och slut räknas inklusive. Kontrollera att identifieraren är unik mellan länder. Rader utan identifierare ingår i radantalet. Samma identifierare kan räknas i flera grupper. Jämför först aktiva rader med webbsumman. Registeruttaget saknar avbrutna utstationeringar. En tidigare webbobservations högre antal kan bero på senare avbrott, rättelser eller olikheter i täckning. Skillnaden är inget mått på antalet avbrott.
