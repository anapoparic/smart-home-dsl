# Rečnik pojmova – DSL za pametnu kuću

Rečnik pokriva sve pojmove jezika: klase metamodela, veze koje se crtaju, svojstva i pojmove koji opisuju šta kuća radi kad se model izvrši. U kodu se koriste engleska imena.

## Klase metamodela

| Pojam | Vrsta | Značenje |
| --- | --- | --- |
| Home | klasa | Jedna kuća koja se modeluje. Sadrži prostorije, uređaje, pravila i režime. |
| Room | klasa | Prostorija u kući, npr. Dnevna ili Hodnik. Na crtežu je kontejner u koji se crtaju uređaji. |
| Device | apstraktna klasa | Uređaj u kući. Ima jedinstveno ime i nalazi se u jednoj prostoriji. |
| Sensor | klasa (nasleđuje Device) | Uređaj koji meri jednu veličinu. Brojčani senzor ima opseg i jedinicu, a tekstualni listu dozvoljenih vrednosti. Primeri: `temp`, `motion`. |
| Actuator | klasa (nasleđuje Device) | Uređaj koji kuća prebacuje između zadatih stanja, npr. `on`/`off`. Primeri: `fan`, `lamp`. |
| Rule | klasa | Pravilo „kada važi uslov, izvrši akcije“. Ima ime, tačno jedan uslov i bar jednu akciju. |
| Condition | apstraktna klasa | Uslov pravila, koji je u trenutku provere tačan ili netačan. |
| Comparison | klasa (nasleđuje Condition) | Poredi trenutnu vrednost senzora sa zadatom vrednošću, npr. `temp > 25`. |
| TimeCondition | klasa (nasleđuje Condition) | Uslov nad trenutnim vremenom, posle ili pre zadatog vremena, npr. `time after 18:00`. |
| AndCondition | klasa (nasleđuje Condition) | Tačan je kada su tačni svi njegovi delovi (2 ili više). |
| Action | apstraktna klasa | Korak koji pravilo izvršava. Akcije jednog pravila izvršavaju se redom. |
| SetState | klasa (nasleđuje Action) | Postavlja aktuator u jedno od njegovih stanja, npr. `fan = on`. |
| Wait | klasa (nasleđuje Action) | Čeka zadati broj sekundi pre sledeće akcije, npr. `wait 120`. |
| Mode | klasa | Režim, npr. Noć: grupa pravila koja važe samo dok je režim uključen. |

## Veze

| Pojam | Vrsta | Značenje |
| --- | --- | --- |
| reads | referenca Rule → Sensor | Pokazuje na senzor koji pravilo koristi u uslovu. Pravilo sme da čita samo senzore sa kojima je ovako povezano. |
| controls | referenca Rule → Actuator | Pokazuje na aktuator čije stanje pravilo menja. |
| includes | referenca Mode → Rule | Pokazuje na pravilo koje važi dok je režim uključen. |

## Svojstva (atributi)

| Pojam | Pripada | Značenje |
| --- | --- | --- |
| name | Home, Room, Device, Rule, Mode | Ime objekta. Ime uređaja je jedinstveno u kući. |
| Opseg (minValue, maxValue) | Sensor | Najmanja i najveća vrednost koju brojčani senzor može da izmeri. Ako su zadate obe, važi minValue < maxValue. |
| Jedinica (unit) | Sensor | Jedinica merenja, npr. °C ili %. |
| Dozvoljene vrednosti (values) | Sensor | Vrednosti koje tekstualni senzor može da javi, npr. `detected` i `none`. |
| Stanja (states) | Actuator | Vrednosti koje aktuator može da ima, npr. `on` i `off`. Bar jedno. |
| Stanje (state) | SetState | Stanje u koje akcija postavlja aktuator; mora biti jedno od njegovih stanja. |
| Operator | Comparison | Znak poređenja: `>`, `<`, `>=`, `<=`, `==`, `!=`. Za tekstualne senzore samo `==` i `!=`. |
| Vrednost (value) | Comparison | Broj (`25`, `-3.5`) ili reč bez navodnika (`detected`). Mora biti u opsegu ili među dozvoljenim vrednostima senzora. |
| Vrsta (kind) | TimeCondition | `after` (od tog vremena, uključujući) ili `before` (strogo pre tog vremena). |
| Vreme (time) | TimeCondition | Doba dana u 24-časovnom formatu `HH:MM`, npr. `18:00`. |
| Sekunde (seconds) | Wait | Koliko sekundi akcija čeka, ceo broj. |

## Pojmovi izvršavanja (semantika)

Ovi pojmovi nisu deo metamodela, već opisuju šta model znači kad se pokrene.

| Pojam | Značenje |
| --- | --- |
| Aktivan režim | Režim koji je trenutno uključen. Njegova pravila se proveravaju. |
| Aktivno pravilo | Pravilo koje se trenutno proverava: ono koje nije ni u jednom režimu (važi uvek) ili je u bar jednom aktivnom režimu. |
| Okidanje pravila | Trenutak kada uslov aktivnog pravila postane tačan, pa se njegove akcije izvrše redom. |
| Trenutna vrednost senzora | Poslednja vrednost koju je senzor javio. |
| Scenario | Ulaz za simulaciju: niz događaja kroz vreme (vrednosti senzora, uključivanje režima). |
| Simulacija | Izvršavanje generisanog koda nad scenarijem; ispisuje šta je kuća uradila. |
