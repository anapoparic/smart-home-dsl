# Rečnik pojmova – DSL za pametnu kuću

Rečnik pokriva sve pojmove jezika: klase metamodela, veze, svojstva i pojmove koji opisuju šta kuća radi kad se model izvrši. U kodu se koriste engleska imena.

## Klase metamodela

| Pojam | Vrsta | Značenje |
| --- | --- | --- |
| Home | klasa | Jedna kuća koja se modeluje. Sadrži bar jednu prostoriju, uređaje, pravila i režime. |
| Room | klasa | Prostorija u kući, npr. Dnevna ili Hodnik. Na crtežu je okvir u koji se crtaju uređaji. |
| Device | apstraktna klasa | Uređaj u kući. Ima jedinstveno ime i nalazi se u tačno jednoj prostoriji. |
| Sensor | klasa (nasleđuje Device) | Uređaj koji meri jednu veličinu. Tekstualni senzor ima listu dozvoljenih reči, a brojčani opseg i jedinicu, koji su opcioni. Primeri: `motion`, `temp`. |
| Actuator | klasa (nasleđuje Device) | Uređaj kojim kuća upravlja. Ima ili listu stanja, npr. `off`/`on`, ili opseg brojeva, npr. 5..30 °C. Primeri: `fan`, `lamp`, `grejac`. |
| Rule | klasa | Pravilo „kada važi uslov, izvrši akcije“. Ima ime, tačno jedan uslov i bar jednu akciju. |
| Condition | apstraktna klasa | Uslov, koji je u trenutku provere tačan ili netačan. Pripada tačno jednom vlasniku: pravilu ili složenom uslovu (AndCondition, OrCondition, NotCondition). |
| Comparison | klasa (nasleđuje Condition) | Poredi trenutnu vrednost senzora sa zadatom vrednošću, npr. `temp > 25`. Može da traži i da poređenje važi neko vreme, npr. `temp > 25 for 10min`. |
| TimeCondition | klasa (nasleđuje Condition) | Uslov nad trenutnim vremenom: posle ili pre zadatog vremena, ili u intervalu, npr. `time after 18:00` ili `time between 18:00 and 23:00`. |
| AndCondition | klasa (nasleđuje Condition) | Tačan je kada su tačni svi njegovi delovi (2 ili više). |
| OrCondition | klasa (nasleđuje Condition) | Tačan je kada je tačan bar jedan njegov deo (2 ili više). |
| NotCondition | klasa (nasleđuje Condition) | Tačan je kada je njegov jedini deo netačan. |
| Action | apstraktna klasa | Korak koji se izvršava kad se pravilo okine. Pripada tačno jednom vlasniku: pravilu ili akciji Repeat. |
| SetState | klasa (nasleđuje Action) | Postavlja aktuator sa listom stanja u jedno od tih stanja, npr. `fan = on`. |
| SetValue | klasa (nasleđuje Action) | Postavlja brojčani aktuator na zadatu vrednost, npr. `grejac = 22`. |
| Wait | klasa (nasleđuje Action) | Čeka zadato vreme pre sledeće akcije, npr. `wait 2min`. |
| Notify | klasa (nasleđuje Action) | Šalje poruku, npr. `notify "Grejem"`. |
| Repeat | klasa (nasleđuje Action) | Ponavlja svoje akcije zadati broj puta. Piše se u tekstu akcija, npr. `repeat 3 (lamp = off, wait 1s, lamp = on)`. Unutar Repeat nije dozvoljen drugi Repeat. |
| Mode | klasa | Režim, npr. Noc: grupa pravila koja važe samo dok je režim uključen. Može da ima vreme važenja, npr. 22:00-06:00. |

Uslov i akcije pravila pišu se kao tekst u poljima `condition` i `actions` oblika Rule. Parser (textX) pretvara tekst u objekte metamodela. Na primer, `temp > 25 and (motion == detected or not window == closed)` postaje stablo `AndCondition → (Comparison, OrCondition → (Comparison, NotCondition → Comparison))`.

Operatori `and`, `or` i `not` pišu se u tekstu. Prioritet je `not` > `and` > `or`, a zagrade ga menjaju. Akcije se razdvajaju zarezom, npr. `lamp = on, wait 2min, lamp = off`.

## Tipovi podataka

| Pojam | Vrsta | Značenje |
| --- | --- | --- |
| Operator | nabrajanje | Znak poređenja: `GT` (`>`), `LT` (`<`), `GE` (`>=`), `LE` (`<=`), `EQ` (`==`), `NE` (`!=`). U tekstu uslova piše se znak. |
| TimeKind | nabrajanje | Vrsta vremenskog uslova: `AFTER`, `BEFORE`, `BETWEEN`. U tekstu uslova piše se `after`, `before`, `between`. |
| Value | tip podatka | Broj (`25`, `-3.5`) ili reč bez navodnika (`detected`). |
| Time | tip podatka | Doba dana u 24-časovnom formatu `HH:MM`, od `00:00` do `23:59`. |

## Imena i tipovi u kodu

Na dijagramu i u poljima draw.io oblika atributi su u camelCase (`minValue`), a u `metamodel/concepts.py` u snake_case (`min_value`). Loader prevodi imena.

| Na dijagramu | U `concepts.py` |
| --- | --- |
| `String` | `str` |
| `Real` | `float` |
| `Integer` | `int` |
| `Time` | `datetime.time` |
| `Value` | `float \| str` |
| `[0..1]` | `X \| None = None` |
| `[0..*]` | `list[X]` (podrazumevano prazna lista) |
| `«enumeration»` | Python `Enum` |

## Veze

Kompozicija znači da roditelj poseduje dete, a referenca da objekat samo pokazuje na drugi.

| Pojam | Vrsta | Značenje |
| --- | --- | --- |
| rooms, devices, rules, modes | kompozicije Home → Room, Device, Rule, Mode | Sve što kuća sadrži. Prostorija mora da bude bar jedna, a ostalo je opciono. |
| room | referenca Device → Room | Prostorija u kojoj se uređaj nalazi, tačno jedna. |
| condition | kompozicija Rule → Condition | Uslov pravila, tačno jedan. |
| actions | kompozicija Rule → Action i Repeat → Action | Akcije koje se izvršavaju, bar jedna. Redosled je bitan. |
| parts | kompozicija AndCondition → Condition i OrCondition → Condition | Delovi složenog uslova, bar dva. |
| operand | kompozicija NotCondition → Condition | Uslov koji se negira, tačno jedan. |
| sensor | referenca Comparison → Sensor | Senzor čija se vrednost poredi, tačno jedan. |
| actuator | referenca SetState → Actuator i SetValue → Actuator | Aktuator koji akcija postavlja, tačno jedan. |
| reads | referenca Rule → Sensor | Strelica ka senzoru koji pravilo koristi. Svaki senzor iz uslova pravila mora da bude ovako povezan. |
| controls | referenca Rule → Actuator | Strelica ka aktuatoru kojim pravilo upravlja. Svaki aktuator iz akcija pravila mora da bude ovako povezan. |
| includes | referenca Mode → Rule | Strelica ka pravilu koje važi dok je režim uključen. Pravilo može da bude u više režima ili ni u jednom. |

## Svojstva (atributi)

| Pojam | Pripada | Značenje |
| --- | --- | --- |
| Ime (name) | Home, Room, Device, Rule, Mode | Ime objekta. Imena uređaja, prostorija, pravila i režima su jedinstvena u kući. Ime sme da sadrži samo slova, cifre i `_` i ne počinje cifrom (`HladiNoć` da, `Hladi-Noć` i `2Svetlo` ne). |
| Opseg (minValue, maxValue) | Sensor, Actuator | Najmanja i najveća vrednost. Kod brojčanog aktuatora obe su obavezne, a kod senzora opcione. Ako su zadate obe, važi minValue < maxValue. |
| Jedinica (unit) | Sensor, Actuator | Jedinica brojčane vrednosti, npr. °C ili %. Opciona je. |
| Dozvoljene vrednosti (values) | Sensor | Reči koje tekstualni senzor može da javi, npr. `clear` i `detected`. Senzor koji ih ima nema opseg. |
| Stanja (states) | Actuator | Uređena lista od bar dva stanja, npr. `off` i `on`. Prvo stanje je početno. Aktuator koji ih ima nema opseg. |
| Operator (operator) | Comparison | Znak poređenja. Za tekstualne senzore samo `==` i `!=`. |
| Vrednost (value) | Comparison | Vrednost sa kojom se senzor poredi. Mora biti u opsegu ili među dozvoljenim vrednostima senzora. |
| Trajanje uslova (forSeconds) | Comparison | Koliko sekundi poređenje mora neprekidno da važi. Opciono je i veće od 0. |
| Vrsta (kind) | TimeCondition | `after` (od tog vremena, uključujući), `before` (strogo pre tog vremena) ili `between` (od prvog do drugog vremena). |
| Vreme (time) | TimeCondition | Zadato vreme, a kod `between` početak intervala. |
| Kraj intervala (endTime) | TimeCondition | Zadaje se samo za `between` i razlikuje se od početka. |
| Stanje (state) | SetState | Stanje u koje akcija postavlja aktuator; mora biti jedno od njegovih stanja. |
| Vrednost (value) | SetValue | Broj na koji akcija postavlja aktuator; mora biti u njegovom opsegu. |
| Sekunde (seconds) | Wait | Koliko sekundi akcija čeka, ceo broj veći od 0. |
| Poruka (message) | Notify | Tekst poruke koja se šalje. |
| Broj ponavljanja (count) | Repeat | Koliko puta se akcije ponavljaju, ceo broj veći od 0. |
| Vreme važenja (startTime, endTime) | Mode | Kada se režim uključuje i isključuje. Opciono je, ali se oba vremena zadaju zajedno i međusobno se razlikuju. |

Trajanje se u tekstu piše sa jedinicom (`s`, `min` ili `h`), a u modelu se čuva u sekundama: `wait 2min` postaje `seconds = 120`.

## Pojmovi izvršavanja (semantika)

Ovi pojmovi nisu deo metamodela, već opisuju šta model znači kad se pokrene.

| Pojam | Značenje |
| --- | --- |
| Aktivan režim | Režim koji je trenutno uključen. Režim sa vremenom važenja uključuje se i isključuje sam, a režim bez njega ručno. |
| Aktivno pravilo | Pravilo koje se trenutno proverava: ono koje nije ni u jednom režimu (važi uvek) ili je u bar jednom aktivnom režimu. |
| Okidanje pravila | Trenutak kada uslov aktivnog pravila postane tačan, pa se njegove akcije izvrše redom. Pravilo se ne okida iznova dok uslov i dalje važi. |
| Čekanje | Dok traje `wait`, stoji samo to pravilo, a ostala rade dalje. |
| Interval preko ponoći | Interval čiji je kraj sledećeg dana, npr. od 22:00 do 06:00. Dozvoljen je i u uslovu i kod režima. |
| Trenutna vrednost senzora | Poslednja vrednost koju je senzor javio. |
| Početna vrednost aktuatora | Vrednost na početku simulacije: prvo stanje iz liste, a kod brojčanog aktuatora sredina opsega, (minValue + maxValue) / 2. |
| Scenario | Ulaz za simulaciju: niz događaja kroz vreme (vrednosti senzora, ručno uključivanje režima). |
| Simulacija | Izvršavanje generisanog koda nad scenarijem. Ispisuje koja su se pravila okinula, kako su se promenila stanja aktuatora i koje su poruke poslate. |
