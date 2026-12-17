# Movie Finder

A machine learning final project comparing ways to recommend movies using **MovieLens Latest Small**.

**Research question:** Which approach recommends movies a user will like most effectively: text-based similarity, rating-based collaborative filtering, or a combination?

The main planned output is a ranked list of 10 unseen movies for an existing user. A secondary demo can find movies similar to a selected title. These are different tasks: a convincing similar-movie demo alone does not prove personalized recommendation quality.

## Current progress

The repository contains exploratory analysis, preprocessing, versioned evaluation splits, and a validation-only popularity baseline with a reusable evaluator. TF-IDF, MiniLM, KNN, and model comparisons remain future work.

| File or folder | Current purpose |
| --- | --- |
| `01_data_collection_and_EDA.ipynb` | Loads local CSV files; explores ratings, users, genres, popularity, and data quality |
| `02_data_cleaning_and_preprocessing.ipynb` | Cleans metadata and ratings, creates movie text, and saves a per-user chronological split |
| `data/` | Original MovieLens files and the provider's README and license |
| `processed_data/cleaned_movies.csv` | Cleaned catalog: 9,742 movies |
| `processed_data/cleaned_ratings.csv` | Cleaned interactions: 100,836 ratings from 610 users |
| `processed_data/movie_content.csv` | Movie IDs, titles, genres, and `content_text` |
| `processed_data/train_ratings.csv` | 80,419 earlier rating events |
| `processed_data/test_ratings.csv` | 20,417 later rating events |

The current notebooks use `movies.csv` and `ratings.csv`. Although `tags.csv` and `links.csv` are present, they are not used. Movie text contains **titles and genres**, not plot summaries or reviews.

## Setup and run

Use Python 3.10 or later. From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy pandas matplotlib seaborn scikit-learn jupyter ipykernel
jupyter lab
```

Open Notebook 01, then Notebook 02, and run their cells in order with the repository root as the working directory. Notebook 02 rewrites the five CSV outputs in `processed_data/`; preserve originals in `data/`.

These are setup instructions, not a claim that this environment has been installed or the notebooks rerun. There is currently no pinned dependency file. Record tested versions when adding the model notebooks.

For the later MiniLM experiment, install `sentence-transformers` in the same environment. Its first model load requires downloading pretrained weights; the existing EDA and cleaning notebooks do not need this download.

## Planned model comparison

| Approach | What it learns or uses | Role in the project |
| --- | --- | --- |
| Popularity baseline | Counts ratings using training interactions only | Simple benchmark every model must be compared against |
| TF-IDF + cosine similarity | Fits vocabulary and word weights to allowed movie text | First content-based model |
| `all-MiniLM-L6-v2` + cosine similarity | Uses a pretrained text encoder to create movie vectors | Comparison with pretrained representations; no initial fine-tuning |
| Item-based KNN collaborative filtering | Computes movie relationships from training rating patterns | Learns from user interactions rather than titles |
| Hybrid, optional | Combines selected content and collaborative scores | Add only after individual approaches are evaluated |

**Cosine similarity is a comparison formula, not a separately trained model.** TF-IDF and MiniLM are alternative ways to represent text; do not combine them before measuring them individually. Using pretrained MiniLM without fine-tuning means extracting features, not training a neural network from scratch.

For a manageable final project, finish the baseline and TF-IDF first. Add MiniLM and KNN as separate experiments. Keep the hybrid optional. If your course requires supervised parameter training or a model trained from scratch, confirm the rubric before treating these methods as sufficient; fitting TF-IDF or KNN is different from optimizing neural-network weights.

## What to do next

### 1. Define the evaluation before building more models

The split-only notebook `experiment/03_baseline_and_evaluation.ipynb` is now available. The shared evaluator is now in `experiment/evaluation.py`, with the validation-only popularity run in `experiment/04_popularity_baseline.ipynb`; create any new notebooks under `experiment/`.

- Keep the existing test ratings out of model selection. Create an earlier/later validation split **inside the training ratings** to choose settings; do not overwrite the existing saved files during this step.
- Define a relevant movie in advance, for example a held-out rating of **4.0 or higher**. This threshold is now implemented in the popularity validation experiment.
- Build each user's preference profile using training interactions only, initially averaging vectors of movies rated at least 4.0. Use a training-popularity fallback when there are no such movies.
- Exclude all movies that user already rated in the fitting data, including low-rated movies.
- Use the same eligible users, candidate movie catalog, and recommendation length for every method. Prefer ranking the full eligible catalog rather than different sampled negatives for each method.
- Report **Recall@10** (how many held-out liked movies were found), **NDCG@10** (whether liked movies appear near the top), and optionally Precision@10. State how users with no held-out liked movies are handled and report their count.
- Report catalog coverage, recommendation time, and cold-start behavior alongside ranking quality. An unrated movie is unknown, not a confirmed dislike.
- Use a simple popularity baseline ranked by training rating count, with a deterministic movie-ID tie-break. Never use full-data popularity to score held-out users.

Choose a primary metric, such as NDCG@10, before comparing models. Report equal-user averages and, if feasible, paired bootstrap confidence intervals over users. Only call a method better when its measured results support that conclusion.

### 2. Build TF-IDF recommendations

Create a proposed `04_tfidf_recommendation.ipynb` using `movie_content.csv`.

Fit TF-IDF under the declared catalog policy, build user profiles from fitting ratings, score unseen movies with cosine similarity, and evaluate against popularity. Also show a few similar-movie examples, clearly separated from the personalized evaluation. Tune text settings on validation only.

### 3. Compare pretrained MiniLM

Create a proposed `05_minilm_recommendation.ipynb`. Encode the **same movie text**, reuse the same profile rule and evaluator, and compare with TF-IDF. Save the model identifier and revision, configuration, and encoding time.

Titles and genres offer limited information about story or themes. Whether MiniLM improves this dataset is an experiment, not a guarantee. Adding plots later changes the input data and should be reported as a separate experiment.

### 4. Add collaborative filtering

Create a proposed `06_knn_collaborative_filtering.ipynb`. Use an item-based method with a documented treatment of missing ratings, similarity, overlap, and neighborhood size. Choose settings on validation only.

Missing ratings are not zero-star opinions. A sparse matrix may use zeros internally to represent missing entries, but similarity and scoring must explicitly account for that representation. Provide a common fallback for movies without training ratings and for users with insufficient history.

### 5. Compare, explain, and demonstrate

Create a proposed `07_model_comparison.ipynb`. After choosing settings on validation, refit on the allowed training data and score the final test once. Show the baseline and every implemented model in one table, including failures and runtime. Add a hybrid only if time permits, with blend weights selected on validation and scores put on a comparable scale.

Finish with a small notebook demo or Streamlit interface: select a user or movie, show recommendations and their titles/genres, and explain limitations. Build the interface after evaluation works. The final report should cover the question, data, preprocessing, methods, evaluation protocol, results, examples, and limitations.

## Evaluation issues already identified

These observations come from reading the notebook code and inspecting the saved CSV files, not from rerunning the notebooks or training models.

- **Original split has no validation set.** Use the versioned train/validation/test files described below for future experiments.
- **Timestamp ties:** 130 of 610 users have the same timestamp at the train/test boundary. The current sort uses `movieId` to break ties. The v2 splits below keep these groups intact; the original files are preserved. Equal timestamps do not establish which rating came first.
- **Per-user chronology is not global chronology.** Another user's training rating can occur after a target user's test event. Describe the existing protocol as a per-user offline holdout; do not claim a strict simulation of future deployment. A global time cutoff would be a separate protocol change.
- **Cold-start movies:** 1,494 movie IDs appear in test ratings but not training ratings, accounting for 1,702 test rows. KNN needs a fallback. Report cold-start results separately without silently removing these cases from only one model's evaluation.
- **Catalog policy:** The movie-content file contains the full catalog. Using all of its text is acceptable only under an explicit fixed-catalog assumption: that metadata is available at recommendation time. Do not use held-out rating values to build features, popularity, similarities, or profiles. A strict historical experiment would also need item-availability rules.
- **Historical data:** The supplied dataset README dates these interactions from 1996 to 2018. Findings describe this dataset and may not represent current viewers or newly released movies.

## Evaluation splits v2 (prepared; no models trained)

Run `experiment/03_baseline_and_evaluation.ipynb` from a fresh kernel, with the working directory set to the repository root or `experiment/`. It reads `processed_data/cleaned_ratings.csv` and preserves all original files. The recorded run used a fresh in-process IPython kernel because this sandbox blocks standard Jupyter TCP ports.

For each user, sort by timestamp then movie ID. Match Notebook 02 with a nominal cut at `int(n * 0.80)`: earlier rows form `train_full`, later rows form test. If the cut divides a timestamp group, move the whole group later. Repeat within `train_full` to hold out validation. If the earlier side would be empty, keep all of that user's rows earlier and leave later empty. Exact proportions can therefore differ from 80/20. This is per-user chronology, not a global time cutoff.

| New file under `processed_data/splits_v2/` | Rows | Users | Purpose |
| --- | ---: | ---: | --- |
| `train.csv` | 63,491 | 610 | Fitting while tuning |
| `validation.csv` | 16,625 | 609 | Choosing settings |
| `test.csv` | 20,720 | 610 | Final scoring only |
| `train_full.csv` | 80,116 | 610 | Train + validation; refitting after settings are frozen |

The nominal test boundary had ties for 130 users; the validation boundary had ties for 128. The empty-earlier fallback affected 0 users at the test boundary and 1 at validation (user 429, whose validation is empty). No users were dropped. Relative to the original test, v2 retains all 20,417 rows and adds 303 rows across 130 users; none are removed.

Across all 610 source users, 22 have no validation rating >=4.0 (21 have validation rows but no such rating, and 1 has no validation rows); 17 have no test rating >=4.0. Validation contains 1,093 movies absent from `train.csv` (1,232 rating rows); test contains 1,500 movies absent from `train_full.csv` (1,710 rating rows).

Assertions passed for exact row conservation, disjoint user/movie pairs, intact timestamp groups, strict per-user chronology on nonempty sides, input-order determinism, saved-file round trips, and unchanged original data hashes. Reruns accept identical output bytes and refuse to overwrite differing CSVs. Full user IDs, movie IDs, boundary diagnostics, old-test changes, and SHA-256 hashes are saved in `experiment/splits_v2_report.json`. No baseline, embeddings, or model was built or trained.

## Popularity baseline progress (validation only)

`experiment/04_popularity_baseline.ipynb` evaluates popularity counts from `splits_v2/train.csv` against `validation.csv`, using the full catalog and excluding every user's training-rated movies. The reusable callback evaluator is `experiment/evaluation.py`; reports and full results are in `experiment/reports/popularity_baseline.md` and `experiment/results/popularity_validation.json`.

The fresh-kernel run evaluated 588 users, excluded 22 with no relevant validation movie, and measured NDCG@10 = 0.083099 (95% user-bootstrap CI 0.070400–0.096246). Recall@10, Precision@10, catalog coverage, latency, cold-start counts, and examples are in the report. All 4 hand-calculated test cases and the current train/validation split checks passed. Test CSVs were not opened or scored; full test-partition assertions were not rerun. No other models were implemented. Next: compare a content-based model using the same evaluator and validation protocol.

## Reproducibility and final-project checklist

- Preserve raw data and record dataset source, file hashes, package versions, seeds, and split rules.
- Document the candidate catalog, relevance threshold, user inclusion rules, tie handling, and fallback behavior.
- Save settings and results for each model; distinguish validation results from final test results.
- Run notebooks from a fresh kernel in order before submission.
- Include at least one simple baseline, an honest comparison, and a discussion of failure cases.
- Keep local AI agent configuration excluded from Git; check for large artifacts before committing.

## Sources and dataset terms

- [MovieLens Latest Small — GroupLens](https://grouplens.org/datasets/movielens/latest/). Preserve `data/README.txt`, including its usage and redistribution conditions. It restricts commercial use without permission.
- F. Maxwell Harper and Joseph A. Konstan. 2015. [The MovieLens Datasets: History and Context](https://doi.org/10.1145/2827872).
- [scikit-learn: TfidfVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).
- [scikit-learn: cosine similarity](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html).
- [Sentence Transformers: semantic textual similarity](https://sbert.net/docs/sentence_transformer/usage/semantic_textual_similarity.html).
- [MiniLM model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2).
