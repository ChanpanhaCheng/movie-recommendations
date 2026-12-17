# Popularity baseline — validation only

## Method and evaluation rules

Count every train.csv rating per movie; count descending, movieId ascending; full catalog; exclude all user training-rated movies.

Top-10 recommendations. Relevant means validation rating >=4.0. NDCG uses binary gains and ideal DCG over min(number relevant, k); Recall keeps every relevant item in its denominator, including movies with no training ratings. Precision divides by k even for short lists. Ranking means weight each eligible user equally.

Evaluated 588 of 610 users; excluded 22: 1 with no validation rows and 21 with validation rows but no relevant movies.

Confidence intervals are 95% percentile bootstrap intervals using 3000 user-resampling draws and seed 20261218. Ranking intervals resample eligible users with the same draws across metrics. Coverage and mean recommendation-time intervals resample all supplied users. Coverage is a union statistic; its resampling interval describes this observed user cohort, not a population catalog-discovery guarantee.

Recommendation timing includes each callable and list materialization, without discarding a warm-up. Setup, loading, assertions, scoring, and bootstrap are excluded. Latency varies between runs.

## Data used

| Dataset | Rows | Users | Distinct movies |
| --- | ---: | ---: | ---: |
| train | 63491 | 610 | 7131 |
| validation | 16625 | 609 | 5140 |
| train_full | 80116 | 610 | 8224 |
| Catalog | 9742 | — | 9742 |

Train_full was read only for split verification and cohort identity. Popularity and seen-item exclusions use train only. No test CSV was opened, hashed, reconstructed, or scored. Train/validation split assertions, exact nested allocation, and their prior recorded hashes passed. Full partition/test assertions remain the prior Notebook 03 checks; they were not rerun against the sealed test file.

## Results

| Measure | Value [95% CI] |
| --- | --- |
| ndcg@10 | 0.083099 [0.070400, 0.096246] |
| recall@10 | 0.074870 [0.061828, 0.088098] |
| precision@10 | 0.059014 [0.050850, 0.067687] |
| Catalog coverage (fraction, all users) | 0.007801 [0.006262, 0.007801] |
| Mean recommendation time (ms/user, all users) | 0.002105 [0.002024, 0.002190] |

Recommended 76 distinct movies from the 9742-movie catalog. Coverage among eligible users only: 0.007801. Total recommendation time: 0.001284 seconds.

## Most popular movies

| movieId | Title | Training rating count |
| ---: | --- | ---: |
| 356 | Forrest Gump (1994) | 260 |
| 318 | Shawshank Redemption, The (1994) | 255 |
| 296 | Pulp Fiction (1994) | 243 |
| 2571 | Matrix, The (1999) | 238 |
| 593 | Silence of the Lambs, The (1991) | 222 |
| 260 | Star Wars: Episode IV - A New Hope (1977) | 205 |
| 110 | Braveheart (1995) | 194 |
| 480 | Jurassic Park (1993) | 186 |
| 589 | Terminator 2: Judgment Day (1991) | 171 |
| 2959 | Fight Club (1999) | 171 |

## Example recommendations and validation likes

The examples use the lowest eligible user IDs, not users selected for good results. Each right-hand cell shows the complete liked-validation list; recommendation positions and validation-like positions are independent.

### User 1

| Recommendation rank | Recommended movie | Liked in validation (rating) |
| ---: | --- | --- |
| 1 | 318: Shawshank Redemption, The (1994) | 1025: Sword in the Stone, The (1963) (5.0) |
| 2 | 296: Pulp Fiction (1994) | 1032: Alice in Wonderland (1951) (5.0) |
| 3 | 593: Silence of the Lambs, The (1991) | 2048: Great Mouse Detective, The (1986) (5.0) |
| 4 | 589: Terminator 2: Judgment Day (1991) | 2137: Charlotte's Web (1973) (5.0) |
| 5 | 2959: Fight Club (1999) | 2139: Secret of NIMH, The (1982) (5.0) |
| 6 | 4993: Lord of the Rings: The Fellowship of the Ring, The (2001) | 3034: Robin Hood (1973) (5.0) |
| 7 | 50: Usual Suspects, The (1995) | 596: Pinocchio (1940) (5.0) |
| 8 | 150: Apollo 13 (1995) | 661: James and the Giant Peach (1996) (5.0) |
| 9 | 527: Schindler's List (1993) | 2078: Jungle Book, The (1967) (5.0) |
| 10 | 7153: Lord of the Rings: The Return of the King, The (2003) | 2090: Rescuers, The (1977) (5.0) |
| — | — | 2096: Sleeping Beauty (1959) (4.0) |
| — | — | 2141: American Tail, An (1986) (5.0) |
| — | — | 1029: Dumbo (1941) (5.0) |
| — | — | 1024: Three Caballeros, The (1945) (5.0) |
| — | — | 2116: Lord of the Rings, The (1978) (5.0) |
| — | — | 2033: Black Cauldron, The (1985) (5.0) |
| — | — | 4006: Transformers: The Movie (1986) (4.0) |
| — | — | 50: Usual Suspects, The (1995) (5.0) |
| — | — | 608: Fargo (1996) (5.0) |
| — | — | 1089: Reservoir Dogs (1992) (5.0) |
| — | — | 1213: Goodfellas (1990) (5.0) |
| — | — | 1617: L.A. Confidential (1997) (5.0) |
| — | — | 2268: Few Good Men, A (1992) (4.0) |
| — | — | 2580: Go (1999) (5.0) |
| — | — | 1804: Newton Boys, The (1998) (5.0) |
| — | — | 2985: RoboCop (1987) (4.0) |
| — | — | 1620: Kiss the Girls (1997) (4.0) |
| — | — | 1805: Wild Things (1998) (4.0) |
| — | — | 2616: Dick Tracy (1990) (4.0) |
| — | — | 2387: Very Bad Things (1998) (5.0) |
| — | — | 954: Mr. Smith Goes to Washington (1939) (5.0) |
| — | — | 1208: Apocalypse Now (1979) (4.0) |
| — | — | 2329: American History X (1998) (5.0) |

### User 2

| Recommendation rank | Recommended movie | Liked in validation (rating) |
| ---: | --- | --- |
| 1 | 356: Forrest Gump (1994) | 48516: Departed, The (2006) (4.0) |
| 2 | 296: Pulp Fiction (1994) | 58559: Dark Knight, The (2008) (4.5) |
| 3 | 2571: Matrix, The (1999) | 68157: Inglourious Basterds (2009) (4.5) |
| 4 | 593: Silence of the Lambs, The (1991) | 86345: Louis C.K.: Hilarious (2010) (4.0) |
| 5 | 260: Star Wars: Episode IV - A New Hope (1977) | — |
| 6 | 110: Braveheart (1995) | — |
| 7 | 480: Jurassic Park (1993) | — |
| 8 | 589: Terminator 2: Judgment Day (1991) | — |
| 9 | 2959: Fight Club (1999) | — |
| 10 | 1196: Star Wars: Episode V - The Empire Strikes Back (1980) | — |

### User 3

| Recommendation rank | Recommended movie | Liked in validation (rating) |
| ---: | --- | --- |
| 1 | 356: Forrest Gump (1994) | 1587: Conan the Barbarian (1982) (4.5) |
| 2 | 318: Shawshank Redemption, The (1994) | 5764: Looker (1981) (4.5) |
| 3 | 296: Pulp Fiction (1994) | 7899: Master of the Flying Guillotine (Du bi quan wang da po xue di zi) (1975) (4.5) |
| 4 | 2571: Matrix, The (1999) | 3024: Piranha (1978) (4.5) |
| 5 | 593: Silence of the Lambs, The (1991) | — |
| 6 | 260: Star Wars: Episode IV - A New Hope (1977) | — |
| 7 | 110: Braveheart (1995) | — |
| 8 | 480: Jurassic Park (1993) | — |
| 9 | 589: Terminator 2: Judgment Day (1991) | — |
| 10 | 2959: Fight Club (1999) | — |

## Cold-start relevance

459 relevant validation user–movie pairs involve movies with zero training ratings: 439 distinct movies across 122 users. They remain in the 7588 total relevant-pair denominator; nothing is removed for cold start.

## Verification and limitations

All 4 hand-calculated test cases passed, covering metric arithmetic, ideal DCG, cold-item denominators, equal-user averaging, seeded bootstrap, seen exclusion, and ascending-ID ties. Full recommendations contain unique catalog IDs, exclude every training-rated movie, and have the requested length.

- Personalization consists only of removing previously rated movies; popularity has no user-specific preference model.
- Missing validation ratings are unknown opinions. Offline misses do not prove a user dislikes a recommendation.
- Full-catalog metadata is assumed available. Per-user chronology does not imply global chronology.
- Cold movies receive zero popularity; highly popular movies dominate exposure.
- Bootstrap ranking intervals describe uncertainty over observed eligible users; they do not include training-data or temporal-shift uncertainty. Latency intervals reflect a single measured pass.
- Validation results are development results. Test remains reserved for the final frozen comparison.

## Reproduction

Run `experiment/04_popularity_baseline.ipynb` in a fresh kernel from the project root or experiment directory. Standard-library evaluator: `experiment/evaluation.py`; baseline: `experiment/popularity.py`; tests: `experiment/test_evaluation.py`. Full metrics, per-user recommendations, example rows, input hashes, settings, and runtime version are saved in `experiment/results/popularity_validation.json`. The recorded run used a fresh in-process IPython kernel because the sandbox prevents normal Jupyter port binding.
