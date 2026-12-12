*** Settings ***
Library           Browser
Library           Process
Suite Setup       Start Game Server
Suite Teardown    Stop Game Server
Test Setup        Open Game Page
Test Tags         web    browser

*** Variables ***
${BASE_URL}       http://127.0.0.1:8000

*** Test Cases ***
Basic AI Plays A Round
    Get Text    h1    ==    Kivi, paperi, sakset
    Get Text    id=setup-title    ==    Valitse pelimuoto
    Click    id=start
    Get Text    id=opponent-label    ==    Tekoäly
    Get Text    id=player-score    ==    0
    Click    button[aria-label="Kivi"]
    Get Text    id=game-status    *=    Hävisit kierroksen.
    Get Text    id=player-score    ==    0
    Get Text    id=opponent-score    ==    1
    Get Text    css=#history li    *=    Kivi – Paperi

Improved AI Learns The Player Move
    Select Options By    id=mode    value    c
    Click    id=start
    Get Text    id=opponent-label    ==    Parannettu tekoäly
    Click    button[aria-label="Kivi"]
    Get Text    id=game-status    *=    Kierros päättyi tasan.
    Get Text    id=draw-count    ==    Tasapelit: 1
    Click    button[aria-label="Paperi"]
    Get Text    id=game-status    *=    Voitit kierroksen!
    Get Text    id=player-score    ==    1
    Get Text    id=opponent-score    ==    0

Back Arrow Returns To Mode Selection
    Click    id=start
    Click    id=back-to-menu
    Get Text    id=setup-title    ==    Valitse pelimuoto
    Get Element States    id=setup    *=    visible
    Get Element States    id=game    *=    hidden

Two Players Choose Their Moves In Turn
    Select Options By    id=mode    value    a
    Click    id=start
    Get Text    id=opponent-label    ==    Pelaaja 2
    Click    button[aria-label="Sakset"]
    Get Text    id=prompt    ==    Pelaaja 2, valitse siirtosi
    Click    button[aria-label="Kivi"]
    Get Text    id=game-status    *=    Hävisit kierroksen.
    Get Text    id=player-score    ==    0
    Get Text    id=opponent-score    ==    1
    Get Text    css=#history li    *=    Sakset – Kivi

First Player Needs A Two-Point Lead To End The Match
    Select Options By    id=mode    value    a
    Click    id=start
    Play Two-Player Round    Paperi    Kivi
    Play Two-Player Round    Kivi    Paperi
    Play Two-Player Round    Paperi    Kivi
    Play Two-Player Round    Kivi    Paperi
    Play Two-Player Round    Paperi    Kivi
    Get Text    id=player-score    ==    3
    Get Text    id=opponent-score    ==    2
    Get Text    id=game-status    *=    Voitit kierroksen!
    Get Element States    button[aria-label="Kivi"]    *=    enabled
    Play Two-Player Round    Paperi    Kivi
    Get Text    id=player-score    ==    4
    Get Text    id=opponent-score    ==    2
    Get Text    id=game-status    ==    Sinä voitit pelin!
    Get Text    id=prompt    ==    Peli on päättynyt. Aloita uusi peli.
    Get Element States    button[aria-label="Kivi"]    *=    disabled

Second Player Reaching Three Wins Ends The Match
    Select Options By    id=mode    value    a
    Click    id=start
    Play Two-Player Round    Kivi    Paperi
    Play Two-Player Round    Kivi    Paperi
    Play Two-Player Round    Kivi    Paperi
    Get Text    id=player-score    ==    0
    Get Text    id=opponent-score    ==    3
    Get Text    id=game-status    ==    Pelaaja 2 voitti pelin.
    Get Text    id=prompt    ==    Peli on päättynyt. Aloita uusi peli.
    Get Element States    button[aria-label="Kivi"]    *=    disabled

Completed Matches Are Saved Across Page Reloads
    Click    id=clear-match-history
    Get Text    id=empty-match-history    ==    Päättyneet pelit näkyvät täällä.
    Select Options By    id=mode    value    a
    Click    id=start
    Play Two-Player Round    Paperi    Kivi
    Get Text    id=empty-match-history    ==    Päättyneet pelit näkyvät täällä.
    Play Two-Player Round    Paperi    Kivi
    Play Two-Player Round    Paperi    Kivi
    Get Text    css=#match-history-list li .match-summary    ==    Pelaaja 2 · 3–0
    Get Text    css=#match-history-list li .match-result    ==    Voitto
    ${status}=    Go To    ${BASE_URL}
    Should Be Equal As Integers    ${status}    200
    Get Text    css=#match-history-list li .match-summary    ==    Pelaaja 2 · 3–0
    Get Text    css=#match-history-list li .match-result    ==    Voitto
    Click    id=clear-match-history
    Get Text    id=empty-match-history    ==    Päättyneet pelit näkyvät täällä.

*** Keywords ***
Play Two-Player Round
    [Arguments]    ${first_move}    ${second_move}
    Click    button[aria-label="${first_move}"]
    Click    button[aria-label="${second_move}"]

Start Game Server
    Start Process    uv    run    python    src/web.py    cwd=${EXECDIR}    alias=game-server
    New Browser    chromium    headless=False
    New Context
    New Page
    Wait Until Keyword Succeeds    15 seconds    500 milliseconds    Navigate To Game

Stop Game Server
    Close Browser
    Terminate Process    game-server

Open Game Page
    Wait Until Keyword Succeeds    15 seconds    500 milliseconds    Navigate To Game

Navigate To Game
    ${status}=    Go To    ${BASE_URL}
    Should Be Equal As Integers    ${status}    200
