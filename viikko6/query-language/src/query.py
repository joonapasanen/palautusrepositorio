import re

from matchers import All, And, PlaysIn, HasAtLeast, HasFewerThan, Or


_TOKEN_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*|>=|=|<|-?\d+")
_IDENTIFIER_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_INTEGER_PATTERN = re.compile(r"-?\d+")
_NUMERIC_ATTRIBUTES = {"goals", "assists", "points"}


class QueryBuilder:
    def __init__(self, matcher=All()):
        self._matcher = matcher

    def plays_in(self, team):
        return QueryBuilder(And(self._matcher, PlaysIn(team)))

    def has_at_least(self, value, attr):
        return QueryBuilder(And(self._matcher, HasAtLeast(value, attr)))

    def has_fewer_than(self, value, attr):
        return QueryBuilder(And(self._matcher, HasFewerThan(value, attr)))

    def one_of(self, *queries):
        matchers = [
            q.build() for q in queries
        ]
        return QueryBuilder(Or(*matchers))

    def build(self):
        return self._matcher


class _QueryParser:
    def __init__(self, query):
        self._tokens = self._tokenize(query)
        self._position = 0

    def parse(self):
        if not self._tokens:
            raise ValueError("Query cannot be empty")

        builder = self._parse_or()
        if self._peek() is not None:
            raise ValueError(f"Unexpected token: {self._peek()}")

        return builder.build()

    def _tokenize(self, query):
        tokens = []
        position = 0
        while position < len(query):
            if query[position].isspace():
                position += 1
                continue

            match = _TOKEN_PATTERN.match(query, position)
            if match is None:
                raise ValueError(f"Unexpected character at position {position}")

            tokens.append(match.group())
            position = match.end()

        return tokens

    def _peek(self):
        if self._position >= len(self._tokens):
            return None
        return self._tokens[self._position]

    def _take(self):
        token = self._peek()
        if token is not None:
            self._position += 1
        return token

    def _take_identifier(self):
        token = self._take()
        if token is None or _IDENTIFIER_PATTERN.fullmatch(token) is None:
            raise ValueError(f"Expected an identifier, got {token!r}")
        return token

    def _take_operator(self):
        token = self._take()
        if token not in {"=", ">=", "<"}:
            raise ValueError(f"Expected an operator, got {token!r}")
        return token

    def _take_integer(self):
        token = self._take()
        if token is None or _INTEGER_PATTERN.fullmatch(token) is None:
            raise ValueError(f"Expected an integer, got {token!r}")
        return int(token)

    def _parse_or(self):
        builders = [self._parse_and()]
        while self._peek() == "or":
            self._take()
            builders.append(self._parse_and())

        if len(builders) == 1:
            return builders[0]
        return QueryBuilder().one_of(*builders)

    def _parse_and(self):
        builder = self._parse_condition(QueryBuilder())
        while self._peek() == "and":
            self._take()
            builder = self._parse_condition(builder)
        return builder

    def _parse_condition(self, builder):
        attribute = self._take_identifier()
        operator = self._take_operator()

        if attribute == "team":
            if operator != "=":
                raise ValueError("The team condition only supports '='")
            return builder.plays_in(self._take_identifier())

        if attribute not in _NUMERIC_ATTRIBUTES:
            raise ValueError(f"Unknown numeric attribute: {attribute}")
        if operator not in {">=", "<"}:
            raise ValueError(f"Unsupported operator for {attribute}: {operator}")

        value = self._take_integer()
        if operator == ">=":
            return builder.has_at_least(value, attribute)
        return builder.has_fewer_than(value, attribute)


def parse(query):
    """Parse a query-language string into a matcher."""
    return _QueryParser(query).parse()
