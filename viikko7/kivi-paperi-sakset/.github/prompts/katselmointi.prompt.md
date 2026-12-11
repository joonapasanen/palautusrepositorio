---
description: 'Katselmoi koodi kurssin periaatteiden mukaan'
agent: 'ask'
---
Katselmoi projektin koodi ja raportoi löydökset listana:

- toisteinen koodi ja DRY-periaatteen rikkomukset
- suunnitteluperiaatteiden noudattaminen, erityisesti toisteisuus ja turhat riippuvuudet
- testien laatu ja kattavuus
- tietoturva esim. onko sovellus käynnistetty debug=True-asetuksella, onko koodissa kovakoodattuja salaisuuksia ja validoidaanko käyttäjän syöte

Työskentelytapa ja raportin muoto:
- katselmointi kohdistuu koko projektiin, eikä sitä saa rajata git diffiin eli viimeisimpiin muutoksiin
- agentti muodostaa ensin luettelon projektin kaikista lähdekoodi- ja testitiedostoista ja käy jokaisen läpi
- agentti tekee katselmoinnin itse, eikä delegoi sitä aliagentille
agentti ei muuta - tiedostoja katselmoinnin aikana
- jokainen näkökulma käsitellään omassa osiossaan, ja jos jostain näkökulmasta ei löydy huomautettavaa, se kerrotaan perusteluineen
- jokaisesta löydöksestä kerrotaan tiedosto ja rivit sekä korjausehdotus
- raportin lopussa luetellaan kaikki läpikäydyt tiedostot