"""Small hand-calculated checks; no project datasets are loaded."""
import math
import unittest
from evaluation import ranking_metrics, evaluate
from popularity import build_popularity


class EvaluationTests(unittest.TestCase):
    def test_binary_metrics_and_cold_denominator(self):
        # Relevant {1,3,99}; 99 is unretrievable here but stays in the denominator.
        m = ranking_metrics([1,2,3], {1,3,99}, k=3)
        self.assertAlmostEqual(m['precision'], 2/3)
        self.assertAlmostEqual(m['recall'], 2/3)
        self.assertAlmostEqual(m['ndcg'], (1 + 1/math.log2(4))/(1 + 1/math.log2(3) + 1/math.log2(4)))

    def test_ndcg_ideal_uses_k_and_short_precision(self):
        self.assertEqual(ranking_metrics([1,2], set(range(1,21)), k=2)['ndcg'], 1)
        self.assertEqual(ranking_metrics([1], {1}, k=10)['precision'], .1)
        self.assertEqual(ranking_metrics([9], {1}, k=10)['ndcg'], 0)
        with self.assertRaises(ValueError): ranking_metrics([], set())
        with self.assertRaises(ValueError): ranking_metrics([1,1], {1})

    def test_count_ties_unrated_catalog_and_all_seen_exclusion(self):
        rows = [dict(userId=1,movieId=2,rating=.5), dict(userId=2,movieId=1,rating=5),
                dict(userId=3,movieId=2,rating=3), dict(userId=3,movieId=1,rating=4)]
        rec, counts, seen, order = build_popularity(rows, [4,3,2,1], k=10)
        self.assertEqual(order, [1,2,3,4]) # Two counts tie; zero-count IDs tie.
        self.assertEqual(rec(1), [1,3,4]) # Low-rated movie 2 is still excluded.
        self.assertEqual(rec(3), [3,4])

    def test_equal_user_average_exclusions_and_reproducible_ci(self):
        kwargs = dict(user_ids=[1,2,3], catalog=[1,2,3], seen={}, relevant={1:{1},2:{2,3}},
                      k=1, bootstrap_draws=50, seed=7)
        a = evaluate(lambda u:[1], **kwargs)
        b = evaluate(lambda u:[1], **kwargs)
        self.assertEqual(a['users_excluded'],1)
        self.assertEqual(a['metrics']['recall@1']['value'],.5) # User mean, not pooled recall 1/3.
        self.assertEqual(a['metrics'], b['metrics'])
        self.assertEqual(a['catalog_coverage']['value'],1/3)
        with self.assertRaises(ValueError):
            evaluate(lambda u:[1], **{**kwargs, 'seen':{1:{1}}})

if __name__ == '__main__': unittest.main()
