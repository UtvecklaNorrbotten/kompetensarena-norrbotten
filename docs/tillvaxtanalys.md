# Konkurser och berörda anställda

Kör `python scripts/tillvaxtanalys.py` från reporoten. GitHub Actions kontrollerar
[tabellkatalogen](https://statistik.tillvaxtanalys.se/PxWeb/api/v1/sv/Tillv%C3%A4xtanalys%20statistikdatabas/Konkurser%20och%20offentliga%20ackord/)
06.17 UTC dagligen. Vid ändring av 05, 13 eller 14 läses hela perioden om för
att även fånga revideringar. Manuell körning med force kan användas vid behov.

I data/tillvaxtanalys innehåller manifest.json metadata, regionordning, SHA-256
och kontrollresultat. Tabell 13 avser berörda anställda och 14 konkurser.
Årsfiler per tabell och geografinivå innehåller perioderna ÅÅÅÅ och ÅÅÅÅMmm
från 2009. År hämtas separat för avslutade kalenderår. Riket och län hämtas
via PxWeb-grupperingar. För varje period gäller källans dimensionsordning
utan Tid, med regionslistan ersatt av regionslistan för vald nivå.
Sista dimensionen varierar snabbast. Index räknas från noll.
För index i missing saknas värde. Läs alltid status för markeringar.
Övriga positioner inom size som saknas i nonzero har värdet noll.

Tabell 05 används enbart för jämförelse av båda måtten för gemensamma
kommunår. Två punkter betyder otillgänglig uppgift eller statistiksekretess.
Prickade värden i 05 ersätts aldrig. Granska sekretess och publiceringsnivå
innan aggregaten används i en publik vy. Inga vyer ingår i denna import.

Års- och månadsvärden jämförs per detaljcell. Summor för kommuner respektive
län jämförs med riket per period och mått. Saknade eller markerade värden
redovisas separat. Numeriska avvikelser, ändrade dimensioner, avbrutna
hämtningar eller ändrad källversion under körning stoppar uppdateringen
före Git-publicering. Granska då körningsloggen och kör om efter utredning.
