# 🎬 Cinematch — Personalized Movie Recommendation System

Cinematch is an interactive movie discovery application that uses machine learning to generate personalized recommendations from movies a user enjoys. It combines movie-content similarity, historical rating patterns, and an XGBoost re-ranking model, then allows users to refine results with feedback.

**Cinematch — Discover your next favorite movie.**

## Application workflow

1. **Choose genres:** Select the genres you are interested in. Recommendations matching more of your selected genres are prioritized.
2. **Choose favorite movies:** Search or browse the catalog and select movies you have enjoyed.
3. **Discover and refine:** Explore recommendations, then Like, Dislike, mark a movie as Not Seen, or add it to your Watchlist.

The Watchlist is accessible from the main navigation and can be downloaded as a CSV file. Feedback selections are reflected in the Watchlist immediately.

## How the recommendation model works

Cinematch uses a multi-stage hybrid recommendation pipeline:

### 1. Item-based collaborative filtering (KNN)

A movie–user ratings matrix is used to calculate cosine similarity between movies. This identifies titles that have similar historical rating patterns.

### 2. Content-based filtering

Movie genres and Tag Genome tag-relevance features are used to represent movie content. Cosine similarity identifies movies with similar characteristics. When Tag Genome information is unavailable for a pair of movies, the content model falls back to genre similarity.

### 3. Hybrid candidate generation

The KNN and content-based similarity scores are combined with equal weights:

- KNN similarity: 50%
- Content-based similarity: 50%

The combined score is used to generate candidate recommendations from the user's selected favorite movies.

### 4. XGBoost re-ranking

An XGBoost classifier re-ranks the candidate movies using five features:

- KNN similarity score
- Content-based similarity score
- Combined hybrid score
- Log-transformed movie rating count
- Number of favorite movies supplied by the user

The model was trained using historical MovieLens ratings to distinguish higher-rated from lower-rated examples. After re-ranking, the current application applies a penalty based on similarity to movies the user has disliked.

The 50/50 blend and re-ranking configuration are the current implementation, not a claim that these settings are optimal. Further ranking evaluation is needed to establish how well the hybrid pipeline performs relative to its individual components.

## How feedback affects recommendations

- **Like:** Adds a positive preference signal and can become an additional recommendation seed.
- **Dislike:** Adds a negative preference signal and contributes to the negative-similarity penalty.
- **Not Seen:** Is neutral; it is not treated as a positive or negative preference. The displayed batch is still temporarily excluded when the user requests another batch to avoid immediate repetition.
- **Watchlist:** Saves a movie for later and excludes it from subsequent recommendations during the current session.

## Data

Cinematch uses the **MovieLens 20M dataset** from GroupLens Research, including movie ratings, genres, and Tag Genome features.

The deployed movie catalog contains 27,278 titles. The application uses precomputed KNN and content-based neighbor tables, along with a trained XGBoost model. The original MovieLens raw data is not included in this repository.

Dataset source: [GroupLens — MovieLens 20M](https://grouplens.org/datasets/movielens/20m/)

## Technology stack

- **Python** — Application and model logic
- **Streamlit** — Interactive web application
- **Pandas and NumPy** — Data processing
- **SciPy and scikit-learn** — Similarity calculations and machine learning utilities
- **XGBoost** — Candidate re-ranking
- **TMDb API** — Movie poster images

## Run locally

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd <YOUR_REPOSITORY_NAME>
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure TMDb posters (optional)

Create `.streamlit/secrets.toml`:

```toml
TMDB_API_KEY = "your_tmdb_api_key"
```

For Streamlit Community Cloud, add `TMDB_API_KEY` under the app's **Settings → Secrets**.

Never commit API keys or other credentials to GitHub. If no API key is configured, the application should use its poster fallback.

### 5. Run the application

```bash
streamlit run app.py
```

## Required deployment files

The application expects these files to be present in the repository:

```text
data/deploy/movie_catalog.csv
models/
├── knn_neighbors_full.csv
├── content_neighbors_full.csv
└── xgboost_ranker.json
```

These are precomputed deployment assets. The model-training scripts use the original MovieLens files under `data/raw/`, which are intentionally not included in this repository.

## Current scope, limitations, and next steps

Cinematch is an academic prototype intended to demonstrate personalized movie discovery. Its recommendations are limited to the catalog and precomputed neighbor relationships included in the deployment.

The XGBoost model uses historical rating-derived labels and a user-level train/test split in its current training script. A more complete evaluation should use a leakage-aware recommendation protocol and compare KNN, content-based, and hybrid ranking performance using metrics such as Precision@10, Recall@10, and NDCG@10. The current settings should be treated as a baseline until that evaluation is completed.

Potential next steps include tuning the hybrid weights, evaluating recommendation diversity, expanding user controls, and testing performance on a separate holdout period.

## Credits and attribution

- Movie ratings, genres, and Tag Genome data: [GroupLens Research](https://grouplens.org/datasets/movielens/)
- Movie posters and metadata: [The Movie Database (TMDb)](https://www.themoviedb.org/)

This product uses the TMDB API but is not endorsed or certified by TMDB.
