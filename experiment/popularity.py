"""Training-count popularity baseline over the full supplied catalog."""
from collections import Counter, defaultdict


def build_popularity(train_rows, catalog, k=10):
    counts = Counter(row['movieId'] for row in train_rows)
    seen = defaultdict(set)
    for row in train_rows:
        seen[row['userId']].add(row['movieId'])
    order = sorted(set(catalog), key=lambda movie: (-counts[movie], movie))

    def recommend(user_id):
        result = []
        for movie in order:
            if movie not in seen.get(user_id, ()):
                result.append(movie)
                if len(result) == k:
                    break
        return result

    return recommend, counts, seen, order
