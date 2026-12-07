# Yrkesbarometern: nytt format och återupptagning

## Format och källor

[Arbetsförmedlingens schemaändring](https://data.arbetsformedlingen.se/information/yrkesbarometer_261013/) gäller från 2026-2. Importen bevarar originalraden och använder `yb_id` som yrkesnyckel i nya utgåvor. Den interna fältnyckeln `yb_concept_id` behålls för befintliga läsare. En oförändrad ID-suffix är inte bevis för jämförbar yrkessammansättning mellan utgåvor.

Hämta [bedömningar och relationer](https://data.arbetsformedlingen.se/prognoser/) från samma utgåva. Relationsfilen innehåller flera yrkesbenämningar per yrke. Den ger unika par av yrke och SSYK4 **inom utgåvan**; bedömningar slås inte ihop på SSYK. Värdet `information.baserat_pa_tax` är bryggans taxonomiversion för det nya formatet, inte en ersättning för ett eventuellt taxonomifält i bedömningens originalrad. Nya relationer hämtas inte ur äldre inline-fält. SHA-256 sparas separat per relationsfil; oförändrad aktuell bedömningsfil får inte dölja en ändrad relationsfil.

För historiska nya utgåvor: arkivera den oförändrade officiella relationsfilen per utgåva i `data/af/yrkesbarometer-relationer/yrkesbarometer_relationer_ÅÅÅÅ-H.json` (eller under `--relations-archive`). När den aktuella bedömningsfilen byter utgåva behöver AF också ha lagt tidigare bedömningar i det officiella historikarkivet. Stoppa vid saknade eller felmatchade filer; den aktiva serien får inte kortas.

## Validera före driftsättning

1. Kör `python scripts/etl_af_yrkesbarometer_publish.py --mode validate` när AF publicerat **båda** filerna. Läget behöver inga produktionsuppgifter och gör inga databasändringar. Stäm av antal i Norrbotten och riket, historik och yrkes-/SSYK-par. Kontrollera det verkliga formatet innan publicering.
2. Tillämpa och verifiera `drizzle/migrations/0060_af_yrkesbarometer_relations_v2.sql` genom projektets granskade Lovable-migrationsprocess. Den byter bryggans uppdateringsfunktion men aktiverar ingen import. Testa atomisk aktivering i en testdatabas före produktionskörning.
3. Sätt GitHub Actions-variabeln `YB_RELATIONS_READY=true` först efter verifieringen och beslut om publicering. Utan den valideras nya källfiler, men ingen nyformatspublicering sker. Spara källfiler och kontrollera den aktiva utgåvan och bryggan efter en godkänd körning.

## Importstoppet i december 2026

Den 2 december togs alla 70 delar (27 720 rader) emot, men finaliseringen svarade 422. Klientens senare abort ersatte den ursprungliga feltexten; grundorsaken till 422 är inte bekräftad. Utgåva 2026-1 förblev aktiv. Efterföljande försök fick 409 eftersom samma nyckel fanns kvar för den ofullbordade batchen.

PR:n återupptar bara en exakt nyckel med verifierad sammanhängande delserie och rätt antal rader/delar. Den laddar inte upp redan verifierade delar. Vid avvisad finalisering sparas databasorsaken på servern utan en efterföljande generell abort. Publika jobbloggar visar bara HTTP-status, en godkänd felrubrik och eventuell SQLSTATE. Inga produktionsbatchar städas bort eller aktiveras genom PR-kontrollen.
