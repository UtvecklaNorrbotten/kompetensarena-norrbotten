# Kompetensarenans designsystem

Gäller publika sidor, inloggning och administration. Gemensamma värden finns i src/styles.css. Använd samma komponenter även i helskärm.

## Form och beteende

1. **8-Point Grid.** Utgå från 8, 16, 24, 32, 48 och 64 px. Använd 4 px för finjusteringar.
2. **Affordance.** Använd knappar för åtgärder och länkar för navigering. För måttval används kan-choices med namngiven grupp, knapp av typen button och aria-pressed. Ett alternativ är aktivt. Båda har centrerad Roboto 400, samma mått och minst 44 px höjd. Aktiv knapp har ljusgrön yta, mörkgrön kant och jämn inre skugga. Övriga har vit yta och jämn yttre skugga. Båda skuggorna har noll förskjutning.
3. **Contrast Ratio.** Sikta på WCAG 2.2 AA. Kontrollera 4,5:1 för vanlig text och 3:1 för stor text och nödvändiga grafiska markeringar. Separera formulärkant från avdelare. Kontrollera även pekar- och fokuslägen.
4. **Empty State.** Beskriv vad som saknas och hur urvalet kan ändras. Vid läsfel erbjud nytt försök. Visa aldrig påhittade statistikvärden.
5. **Micro-interaction.** Kort respons på användarens val. Undvik layoutförskjutning. Respektera reducerad rörelse.
6. **One Accent Colour.** Primär åtgärd använder kan-action med vit text på #487629 och #385F20 vid muspekning. Status och dataserier har egna färger.
7. **Optical Alignment.** Linjera etiketter, axlar och ikoner visuellt. Högerställ antal i tabeller och använd tabellsiffror.
8. **Restraint.** Reservera skuggor för upplevt djup i kontroller. Håll diagramytor lugna.
9. **Skeleton Screen.** Använd kan-loading med role=status vid initial laddning. Behåll läsbar status och skilj laddning från tomt resultat.
10. **Type Scale.** Titillium Web 600 för rubriker, Roboto 400 för brödtext och knappval. PageHeader 32/40 px, ingress 18/20, analysfrågor 20/24, brödtext 16, källor 14 och diagram 12–14.
11. **Visual Hierarchy.** Låt analysfrågan följas av förklaring vid behov, val, diagram, teckenförklaring och källa. I administrationen ska status och fel framgå med text.
12. **Whitespace.** Ge diagram utrymme. Utgå från 16/24 px inuti kort och 32/48 mellan analyser på mobil/dator.

## Statistik och tillgänglighet

13. **Data Visualization.** Återanvänd Visualization för meny och helskärm. Håll isär skalan och etiketter med tickMargin. Välj jämna steg och jämförbara skalor där det är analytiskt rimligt.
14. **Data Integrity.** Skilj noll, bortfall och skyddade värden åt. Ange källa, enhet, geografi, period och metodbrott. Redovisa när ett mått endast finns för riket.
15. **Responsive Design.** GeographyFilter använder källans områden och befintligt geo-val i URL. Län styr kommunen. Kartor hör hemma bland analysfigurerna. Begränsa fast filterpanel till sidokolumn. Tillåt lokal skroll för breda tabeller.
16. **Accessibility.** Testa Tab, Enter, mellanslag, fokus, högkontrast, skärmläsarnamn och 200 % zoom. Använd aldrig enbart färg för att kommunicera status.

## Kontroll före publicering

Prova startsida, analys med lång etikett, helskärm, autentisering och båda adminvyerna vid 320, 390, 1024 och 1440 px. Kontrollera länsbyte från vald kommun, direktlänk, bakåtknapp, saknade värden, laddning och fel. Verifiera att export och tabell återger samma urval som diagrammet.
