import unittest
from football_probability import analyse, half_time_probabilities, implied_probabilities, margin_distribution, score_matrix

class TestModel(unittest.TestCase):
    def test_probabilities_sum_to_one(self):
        r = analyse(1.35, 1.20, rho=-0.10)
        self.assertAlmostEqual(r["home_win"] + r["draw"] + r["away_win"], 1.0, places=6)
    def test_matrix_normalised(self):
        m = score_matrix(2.0, 0.8, rho=-0.1)
        self.assertAlmostEqual(sum(sum(row) for row in m), 1.0, places=6)
    def test_handicap_sums_to_one(self):
        r = analyse(1.35, 1.20)
        for hw, dr, aw in r["handicaps"].values():
            self.assertAlmostEqual(hw + dr + aw, 1.0, places=6)
    def test_implied_no_vig(self):
        self.assertAlmostEqual(sum(implied_probabilities([2.10, 3.05, 2.98])), 1.0, places=6)
    def test_stronger_home_team_wins_more(self):
        self.assertGreater(analyse(2.2, 0.7)["home_win"], analyse(1.0, 1.0)["home_win"])

    def test_margin_distribution_sums_to_one(self):
        dist = margin_distribution(score_matrix(1.5, 1.1, rho=-0.1))
        self.assertAlmostEqual(sum(dist.values()), 1.0, places=9)
        self.assertGreater(dist[0], 0)

    def test_half_time_probabilities_sum_to_one(self):
        probs = half_time_probabilities(1.5, 1.1, rho=-0.1)
        self.assertAlmostEqual(sum(probs.values()), 1.0, places=9)
        self.assertGreater(probs["home"], probs["away"])

if __name__ == "__main__":
    unittest.main()

