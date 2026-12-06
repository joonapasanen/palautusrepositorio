import pytest

from player import Player
from query import parse
from statistics import Statistics


class PlayerList:
    def __init__(self, players):
        self._players = players

    def get_players(self):
        return self._players


def test_parse_team_condition():
    matcher = parse("team = NYR")

    assert matcher.test(Player("Alexis Lafrenière", "NYR", 17, 28))
    assert not matcher.test(Player("Connor McDavid", "EDM", 26, 52))


def test_parse_numeric_at_least_condition():
    matcher = parse("goals >= 10")

    assert matcher.test(Player("Adam Fox", "NYR", 10, 51))
    assert not matcher.test(Player("Player", "NYR", 9, 10))


def test_parse_numeric_fewer_than_condition():
    matcher = parse("goals < 10")

    assert matcher.test(Player("Player", "NYR", 9, 10))
    assert not matcher.test(Player("Player", "NYR", 10, 10))


def test_parse_derived_numeric_attribute():
    matcher = parse("points >= 50")

    assert matcher.test(Player("Connor McDavid", "EDM", 26, 52))
    assert not matcher.test(Player("Player", "EDM", 10, 39))


def test_parse_and_conditions():
    matcher = parse("team = NYR and goals >= 10 and goals < 20")

    assert matcher.test(Player("Alexis Lafrenière", "NYR", 17, 28))
    assert not matcher.test(Player("Player", "NYR", 20, 1))
    assert not matcher.test(Player("Player", "EDM", 17, 28))


def test_query_matches_task_five_example():
    players = [
        Player("Alexis Lafrenière", "NYR", 17, 28),
        Player("Jonny Brodzinski", "NYR", 12, 7),
        Player("Adam Fox", "NYR", 10, 51),
        Player("Artemi Panarin", "NYR", 49, 71),
        Player("Connor McDavid", "EDM", 26, 52),
    ]
    stats = Statistics(PlayerList(players))

    result = stats.matches(parse("team = NYR and goals >= 10 and goals < 20"))

    assert [player.name for player in result] == [
        "Alexis Lafrenière",
        "Jonny Brodzinski",
        "Adam Fox",
    ]


def test_parse_or_with_and_precedence():
    matcher = parse(
        "team = PHI and assists >= 10 and goals < 10 "
        "or team = EDM and points >= 50"
    )
    players = [
        Player("PHI match", "PHI", 9, 10),
        Player("PHI too many goals", "PHI", 10, 10),
        Player("PHI too few assists", "PHI", 9, 9),
        Player("EDM match", "EDM", 26, 24),
        Player("EDM too few points", "EDM", 10, 39),
        Player("Other team", "NYR", 17, 28),
    ]

    assert [player.name for player in players if matcher.test(player)] == [
        "PHI match",
        "EDM match",
    ]


def test_parse_multiple_or_branches():
    matcher = parse(
        "team = NYR or team = PHI or team = EDM"
    )

    assert matcher.test(Player("Player", "PHI", 0, 0))
    assert not matcher.test(Player("Player", "TOR", 0, 0))


@pytest.mark.parametrize(
    "query",
    [
        "",
        "team =",
        "goals >=",
        "unknown >= 10",
        "team >= NYR",
        "goals = 10",
        "goals >= 10 and",
        "team = NYR or or team = EDM",
        "team = NYR & team = EDM",
    ],
)
def test_parse_rejects_malformed_or_unsupported_queries(query):
    with pytest.raises(ValueError):
        parse(query)
