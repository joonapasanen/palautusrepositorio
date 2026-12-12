---
name: ui-testaus
description: 'Testaa sovelluksen web-käyttöliittymän selaimella. Käytä kun käyttöliittymää on muutettu tai kun pyydetään testaamaan käyttöliittymä.'
---
1. Käynnistä sovellus porttiin 8000 komennolla `uv run python src/web.py`
2. Testaus tehdään Playwright MCP:n avulla
3. Testit testaavat, että kaikki 3 pelimuotoa toimivat halutusti. Pelin tulee päättyä kahden voiton johtoon ja virheelliset syötteet tulee hoitaa oikein.
4. Raportoi lopputulokset listana testatuista tilanteista ja niiden lopputuloksista.