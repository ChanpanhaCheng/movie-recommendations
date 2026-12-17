"""Model-independent top-k evaluator. No files, fitting, or test data are loaded here."""
from collections import defaultdict
import math
import random
from statistics import fmean
from time import perf_counter


def ranking_metrics(ranked, relevant, k=10):
    """Binary relevance; short rankings are implicitly padded with misses."""
    if k <= 0:
        raise ValueError('k must be positive')
    ranked = list(ranked)[:k]
    if len(set(ranked)) != len(ranked):
        raise ValueError('Duplicate recommendation IDs')
    relevant = set(relevant)
    if not relevant:
        raise ValueError('No relevant items: exclude this user from ranking means')
    hits = sum(movie in relevant for movie in ranked)
    dcg = sum(1 / math.log2(i + 2) for i, movie in enumerate(ranked) if movie in relevant)
    ideal = sum(1 / math.log2(i + 2) for i in range(min(len(relevant), k)))
    return {'ndcg': dcg / ideal, 'recall': hits / len(relevant), 'precision': hits / k}


def percentile(values, q):
    """Linear interpolation, equivalent to the common percentile convention."""
    values = sorted(values)
    position = (len(values) - 1) * q
    lo, hi = math.floor(position), math.ceil(position)
    return values[lo] + (values[hi] - values[lo]) * (position - lo)


def evaluate(recommend, *, user_ids, catalog, seen, relevant, k=10, bootstrap_draws=3000, seed=20261218):
    """Accept recommend(user_id)->ranked IDs; validate, time, score, and bootstrap.

    Ranking means/CIs: users with >=1 relevant item, paired bootstrap draws across
    the three metrics. Coverage/time: all supplied users, bootstrapped over users.
    Coverage is union(recommended IDs)/full catalog size, not an average per user.
    Latency includes callable execution and ranked-list materialization only;
    it excludes setup, metric checks and bootstrap. No warm-up is discarded.
    Caller supplies exactly the same cohort/catalog/seen/relevance to every model.
    """
    users = sorted(set(user_ids))
    catalog = set(catalog)
    if not users or not catalog or k <= 0 or bootstrap_draws < 2:
        raise ValueError('Nonempty users/catalog, positive k and >=2 bootstrap draws required')
    if set(relevant) - set(users):
        raise ValueError('Relevant users outside evaluation cohort')
    if any(not set(items) <= catalog for items in relevant.values()):
        raise ValueError('Relevant item outside catalog; do not silently remove it')
    per_user = []
    for user in users:
        start = perf_counter()
        ranked = list(recommend(user))[:k]
        seconds = perf_counter() - start
        if len(ranked) != len(set(ranked)):
            raise ValueError(f'Duplicate recommendations for {user}')
        if not set(ranked) <= catalog:
            raise ValueError(f'Noncatalog recommendations for {user}')
        if set(ranked) & set(seen.get(user, ())):
            raise ValueError(f'Training-rated movies recommended for {user}')
        truth = set(relevant.get(user, ()))
        row = {'userId': user, 'recommendations': ranked, 'relevant_count': len(truth),
               'recommendation_seconds': seconds, 'eligible': bool(truth)}
        if truth:
            row.update(ranking_metrics(ranked, truth, k))
        per_user.append(row)
    eligible = [r for r in per_user if r['eligible']]
    if not eligible:
        raise ValueError('No users have relevant held-out items')
    rng = random.Random(seed)
    metric_names = ('ndcg', 'recall', 'precision')
    sampled = {name: [] for name in metric_names}
    # Same indices are used for all metrics. Same seed/cohort pairs future runs.
    for _ in range(bootstrap_draws):
        indices = rng.choices(range(len(eligible)), k=len(eligible))
        for name in metric_names:
            sampled[name].append(fmean(eligible[i][name] for i in indices))
    metrics = {f'{name}@{k}': {'value': fmean(r[name] for r in eligible),
                             'ci95': [percentile(sampled[name], .025), percentile(sampled[name], .975)]}
               for name in metric_names}
    cover_samples, time_samples = [], []
    for _ in range(bootstrap_draws):
        rows = rng.choices(per_user, k=len(per_user))
        union = set().union(*(set(r['recommendations']) for r in rows))
        cover_samples.append(len(union) / len(catalog))
        time_samples.append(fmean(r['recommendation_seconds'] for r in rows))
    union = set().union(*(set(r['recommendations']) for r in per_user))
    eligible_union = set().union(*(set(r['recommendations']) for r in eligible))
    return {'k': k, 'relevance': 'held-out rating >= 4.0',
            'bootstrap': {'draws': bootstrap_draws, 'seed': seed, 'method': 'percentile user bootstrap',
                          'ranking_cohort': 'eligible users', 'coverage_and_time_cohort': 'all users'},
            'users_total': len(users), 'users_evaluated': len(eligible),
            'users_excluded': len(users)-len(eligible),
            'excluded_user_ids': [r['userId'] for r in per_user if not r['eligible']],
            'metrics': metrics,
            'catalog_coverage': {'value': len(union)/len(catalog), 'recommended_unique_movies': len(union),
                                 'catalog_movies': len(catalog),
                                 'ci95': [percentile(cover_samples,.025), percentile(cover_samples,.975)],
                                 'eligible_users_value': len(eligible_union)/len(catalog)},
            'recommendation_time': {'mean_seconds_per_user': fmean(r['recommendation_seconds'] for r in per_user),
                                    'total_seconds': sum(r['recommendation_seconds'] for r in per_user),
                                    'mean_seconds_ci95': [percentile(time_samples,.025), percentile(time_samples,.975)]},
            'per_user': per_user}
