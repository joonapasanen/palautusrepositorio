class TennisGame:
    def __init__(self, player1_name, player2_name):
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.m_score1 = 0
        self.m_score2 = 0
        self.int_to_tennis_point = {
            0: "Love",
            1: "Fifteen",
            2: "Thirty",
            3: "Forty"
        }

    def won_point(self, player_name):
        if player_name == "player1":
            self.m_score1 = self.m_score1 + 1
        else:
            self.m_score2 = self.m_score2 + 1

    def get_tied_score(self):
        if self.m_score1 == 0:
            score = "Love-All"
        elif self.m_score1 == 1:
            score = "Fifteen-All"
        elif self.m_score1 == 2:
            score = "Thirty-All"
        else:
            score = "Deuce"
        return score

    def get_overtime_score(self):
        p1_advantage = self.m_score1 - self. m_score2
        if p1_advantage == 1:
            score = "Advantage player1"
        elif p1_advantage == -1:
            score = "Advantage player2"
        elif p1_advantage >= 2:
            score = "Win for player1"
        else:
            score = "Win for player2"
        return score

    def get_regular_score(self):
        p1_score = self.m_score1
        p2_score = self.m_score2
        return self.int_to_tennis_point[p1_score] + "-" + self.int_to_tennis_point[p2_score]

    def get_score(self):
        if self.m_score1 == self.m_score2:
            score = self.get_tied_score()
        elif self.m_score1 >= 4 or self.m_score2 >= 4:
            score = self.get_overtime_score()
        else:
            score = self.get_regular_score()
        return score
