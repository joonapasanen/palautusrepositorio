# Kyselykieli

Kyselykielellä pelaajasuodattimen voi kirjoittaa merkkijonona sen sijaan, että se rakennetaan kokonaan Python-koodilla. `parse` palauttaa matcher-olion, jonka voi antaa `Statistics.matches`-metodille.

```python
from query import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")

for player in stats.matches(matcher):
    print(player)
```

Edellä oleva kysely valitsee NYR-joukkueen pelaajat, joilla on vähintään 10 mutta alle 20 maalia. Tehtävän esimerkkidatalla tulos on:

```text
Alexis Lafrenière    NYR          17 + 28 = 45
Jonny Brodzinski     NYR          12 + 7  = 19
Adam Fox             NYR          10 + 51 = 61
```

## Syntaksi

Kieli tukee kolmea ehtotyyppiä:

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = XXX` | Pelaajan joukkue on `XXX` | `team = NYR` |
| `<attribuutti> >= <luku>` | Attribuutin arvo on vähintään luku | `assists >= 10` |
| `<attribuutti> < <luku>` | Attribuutin arvo on lukua pienempi | `goals < 20` |

Numeroväitteiden attribuutit ovat `goals`, `assists` ja `points`. `points` on pelaajan maaleista ja syötöistä laskettava kokonaispistemäärä. Vertailuarvo on kokonaisluku.

Ehtoja voi yhdistää pienillä kirjaimilla kirjoitetuilla operaattoreilla `and` ja `or`. `and` sitoo vahvemmin kuin `or`. Sulkeita ei tueta.

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

Kysely tulkitaan näin:

```text
(team = PHI and assists >= 10 and goals < 10)
or
(team = EDM and points >= 50)
```

Kieliopin voi tiivistää seuraavasti:

```text
query        := conjunction ("or" conjunction)*
conjunction  := condition ("and" condition)*
condition    := "team" "=" identifier
             | attribute (">=" | "<") integer
attribute    := "goals" | "assists" | "points"
```

Tyhjä kysely, tuntematon attribuutti, väärä operaattori tai muu virheellinen rakenne aiheuttaa `ValueError`-poikkeuksen.

## Toteutuksen rakenne

`parse` luo sisäisen `_QueryParser`-olion. Jäsennin erottaa merkkijonosta tokenit, jäsentää ensin `and`-ryhmät ja kokoaa niiden tulokset `or`-rakenteeksi. Näin operaattorien etusijajärjestys toteutuu jo jäsennysvaiheessa.

Jäsennin ei toteuta ehtojen vertailulogiikkaa itse, vaan muuntaa ehdot olemassa olevan `QueryBuilder`-rajapinnan kutsuiksi:

- `team = XXX` → `plays_in(XXX)`
- `attribuutti >= luku` → `has_at_least(luku, attribuutti)`
- `attribuutti < luku` → `has_fewer_than(luku, attribuutti)`
- `and`-ryhmä muodostetaan ketjuttamalla ehtoja
- useampi `or`-haara muodostetaan `one_of(...)`-kutsulla

`QueryBuilder.build()` palauttaa matcher-puun juuren. `Statistics.matches` käy pelaajat läpi ja valitsee ne, joiden kohdalla matcher-puun `test(player)` palauttaa toden.

```mermaid
flowchart LR
    Q["Kyselymerkkijono"] --> P["parse / _QueryParser"]
    P -->|tokenisointi ja jäsennys| B["QueryBuilder"]
    B --> M["Matcher-puu"]

    R["PlayerReader"] -->|Player-oliot| S["Statistics"]
    S --> F["matches(matcher)"]
    M --> F
    F --> O["Suodatetut pelaajat"]
```

`and`- ja `or`-rakenteiden muodostus näkyy seuraavassa kuvassa. Jokainen `and`-ryhmä rakennetaan omaksi `QueryBuilder`-haarakseen, ja `one_of` yhdistää haarat `Or`-matcheriksi.

```mermaid
flowchart TD
    Q["Kysely"] --> O["_parse_or"]
    O --> A["_parse_and: haara 1"]
    O --> B["_parse_and: haara 2"]
    A --> AC["Ehtojen ketjutus QueryBuilderilla"]
    B --> BC["Ehtojen ketjutus QueryBuilderilla"]
    AC --> C["one_of(haara 1, haara 2)"]
    BC --> C
    C --> M["Or-matcher"]
```
