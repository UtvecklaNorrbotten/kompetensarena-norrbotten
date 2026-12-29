# Utstationering

[Arbetsmiljöverkets söktjänst](https://www.av.se/arbetsmiljoarbete-och-inspektioner/e-tjanster-och-blanketter/sok-utstationering/) visar pågående anmälningar. [Luleås lösning](https://github.com/Lulea-statistik/Statistik-utstationering) låg till grund för metodjämförelsen.

GitHub Actions har starttiderna 05.35 och 15.17 UTC. Reservkörningen hoppar över datum som redan finns i månadsfilen. Om bara den skyddade dagsbilden finns används den för att återställa månadssumman. Vi läser kommuner och branscher i formuläret, skickar POST med SelectedHitsPerPage=1000 per kommun och följer nästa-länkar med GET även om svaret innehåller färre rader. Sidstorleken påverkar endast grunduppgifterna. Taket för detaljhämtning är separat. collect(doc, code, "GET") testar den äldre frågesträngen. Den 17 december 2026 gav båda samma ID-mängd i Boden, Luleå, Arjeplog och Arvidsjaur efter omhämtning. Vid sidbyte i Luleå återkom ett ID och ett annat saknades. Dubbletter utlöser därför omhämtning. Om försöken tar slut stoppas körningen. Ändringar under hämtningen kan fortfarande ge bortfall.

Varje detalj-ID representerar en visad post som kan omfatta många arbetstagare. Stabilitet över tid är inte säkerställd. Samma arbetstagare kan ingå i flera poster. Försvunna poster är inte bekräftade avslut.

Upp till 3 000 detaljsidor hämtas per körning. Detaljer återanvänds endast för samma post-ID med oförändrad kommun, arbetsgivarnamn, adress och antal. Enbart ändrad bransch upptäcks först vid ny detaljkontroll. Flera branscher kan förekomma inom samma post. Nya, återkommande och ändrade poster prioriteras. Saknas gårdagens dagsbild hämtas detaljer på nytt. Vid 30 dagars ålder krävs ny hämtning. Vid utebliven kontroll av för gamla detaljer blir dessa okända. Bland övriga oförändrade poster dras dagligen ett slumpmässigt stickprov om 5 % avrundat till närmaste heltal. Ändrad branschfördelning vid omkontroll av oförändrade grunduppgifter kortar gränsen till sju dagar de följande 30 dagarna. Det gäller även byten till eller från okänd fördelning. data/utstationering-kontroller/ÅÅÅÅ-MM.json redovisar endast summerade kontroller, kö, fel och avvikelser. Norrbotten prioriteras bland nya poster. Saknade eller ej kontrollerade värden ingår i Okänt. Land avser arbetsgivaren. Branschen är tjänstens tvåsiffriga kod. Kod 00 är okänd och räknas bara när summan inklusive 00 stämmer. Om specificerade koder ensamma balanserar används de. Annars bokförs hela posten som okänd. Ingen yrkeskod härleds från bransch. Täckningen kan ändras under uppstart.

## TLS och driftstörningar

Den 23–29 december 2026 stoppades hämtningen redan vid första HTTPS-anropet (verifieringskod 20). AV:s webbserver presenterade endast slutcertifikatet för www.av.se, inte det mellanliggande DigiCert G5 TLS RSA4096 SHA384 2021 CA1. [DigiCerts officiella certifikatlista](https://knowledge.digicert.com/general-information/digicert-trusted-root-authority-certificates) anger SHA256 C6:27:0A:15:06:91:FB:E1:90:D8:31:F5:13:9B:DF:EE:CF:7B:29:8B:4F:A0:CA:17:30:6A:69:D7:E9:1E:7B:A2 och giltighet t.o.m. 13 april 2031. Det publicerade mellanliggande certifikatet ligger i scripts/certificates och används endast i källans HTTPS-session. Certifikatkontroll och värdnamnskontroll är fortsatt obligatoriska; kedjan måste nå en rot i den ordinarie betrodda CA-listan. Varken ETL-anslutningen eller operativsystemets certifikatlagring ändras. Vid nytt kedjefel: kontrollera den faktiska kedjan igen, stäng inte av verifiering. Tar AV bort felet kan kompletteringen tas bort efter en lyckad källkontroll med ordinarie verifiering.

PR-kontrollen testar formuläret (290 kommuner), Luleås sökning, en detaljsida och enhetstester utan ETL-nycklar eller skrivningar. Produktionskörningen behåller samma insamling, sidstorlek, detaljtak, lagring och månadssummering. Missade dagsbilder skapas inte i efterhand med dagens data. En lucka bryter den sammanhängande 14-dagarsperioden och gallring förblir spärrad tills befintliga villkor uppfylls.

## Lagring

Lovable Cloud lagrar en dagsbild per svenskt kalenderdatum i public.av_postings. Tabellen har RLS och nekar anon och authenticated åtkomst. Den skyddade ETL-rutten /api/public/jobs/company-data använder action=av-postings. En trigger speglar varje nytt uttag i av_posting_intervals. Ett intervall omfattar valid_from till men inte med valid_to. Null betyder öppet. Byte av något fält, även checked, skapar ett nytt intervall. Uteblivet ID stänger intervallet. Ett avbrott i observationerna bryter samtliga intervall. Försvunna ID:n som återkommer får en ny period.

av_posting_checks sparar kontrollstatus och antal för varje datum. Hela den återskapade JSONB-dagsbilden måste vara identisk med originalet. Kontrollen avser lagringens riktighet och kan inte upptäcka alla källfel. Vid speglingsfel behålls originalet. Historisk inläsning (live=false) ingår inte i provperioden. Kontrollera live, verified, failures, first_verified_at och purged_at. Kör vid behov docs/utstationering-kontroll.sql i behörig miljö.

Ordinarie radering via ETL är spärrad. Automatisk gallring kräver en följd av minst 14 felfria live-dagar och minst 14 dygn sedan första verifieringen i följden. Avbrott eller fel bryter följden. Ej verifierade kontroller stoppar gallringen. Varje kandidat kontrolleras åter mot originalet inklusive kontrollsumma för hela dagsbilden. Inga enskilda företagsuppgifter ersätts med hashvärden. Högst fem dagsbilder utanför de senaste 30 kalenderdagarna rensas per körning. Intervall och kontrollhistorik behålls. Insamlingen läser tillbaka och jämför hela dagsbilden innan månadsfilen sparas.

Nyckeln i rows är Arbetsmiljöverkets detalj-ID. employer och place sparas i klartext. registration är registreringsnumret som text och labels innehåller tjänsternas branschbenämningar per kod. Dessa fält samt land kommer från detaljsidan och kan saknas innan den kontrollerats. Kombinationen av registreringsland och nummer behöver granskas innan unika företag räknas. Tillfälliga dagsfiler och cache i GitHub används inte längre. Äldre artefakter från före övergången innehåller bara tidigare hashade identifierare samt övriga statistikfält.

data/utstationering/ÅÅÅÅ-MM.json innehåller löpande månadssummor för 00, län och kommuner. Bara en observation per svenskt datum ingår. Git sparar tidigare versioner av månadssummorna.

Persondagar är summan av rapporterade dagsantal. Medel, min och max gäller observerade dagar. Missade dagar utelämnas. Bransch, land och yrke summeras var för sig i persondagar. Dela med dagar för dagsmedel. Adresser, arbetsgivarnamn och poster med suffix _summa summerar dagliga antal. Namn och adress är ungefärliga mått på arbetsgivare och arbetsplatser.

## Jämförelse med registeruttag

Kör lokalt utanför repot i en miljö godkänd för individdata. Ladda aldrig upp registret eller individuppgifter till GitHub. Använd ett behörigt uttag av dagsbilden för rätt datum. För jämförelsen räcker en JSON med date och rows, där varje post bara behöver geo och n. Använd löpnummer som nycklar vid export. Förbered semikolonseparerad UTF-8 med en rad per utstationering och arbetstagare. Behåll identifierare som text. Utelämna namn.

Obligatoriska kolumner är arbetstagar_id, start och slut (ÅÅÅÅ-MM-DD). För geografiskt urval krävs kommun med fyrsiffrig arbetskommunkod. Valfria kolumner är arbetsgivar_id, land, sni och yrkeskod. Kontrollera landets betydelse, SNI-version och yrkeskodernas kvalitet före jämförelse. Förväxla inte arbetsgivarens SNI med tjänstens bransch.

Exempel på lokal körning för Norrbotten

    python jamfor_utstationering.py register.csv latest.json --geo 25

Utan urval krävs ett rikstäckande register. Start och slut räknas inklusive. Kontrollera att identifieraren är unik mellan länder. Rader utan identifierare ingår i radantalet. Samma identifierare kan räknas i flera grupper. Jämför först aktiva rader med webbsumman. Registeruttaget saknar avbrutna utstationeringar. En tidigare webbobservations högre antal kan bero på senare avbrott, rättelser eller olikheter i täckning. Skillnaden är inget mått på antalet avbrott.
