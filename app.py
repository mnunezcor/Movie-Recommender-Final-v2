from __future__ import annotations

import re
from typing import Any

import pandas as pd
import streamlit as st

from hybrid import recommend_hybrid
from posters import get_poster_url


# -----------------------------------------------------------------------------
# Page configuration and visual theme
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Cinematch | Discover your next favorite",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    :root {
        --cinema-bg: #0b1120;
        --cinema-panel: #111b2e;
        --cinema-panel-2: #17243a;
        --cinema-border: rgba(148, 163, 184, .20);
        --cinema-text: #f3f6fb;
        --cinema-muted: #a8b4c7;
        --cinema-blue: #79b8f2;
        --cinema-blue-dark: #245b91;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 0%, rgba(36, 91, 145, .20), transparent 30%),
            radial-gradient(circle at 90% 12%, rgba(89, 75, 145, .12), transparent 28%),
            var(--cinema-bg);
        color: var(--cinema-text);
        font-family: 'DM Sans', sans-serif;
    }

    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stToolbar"] { right: 1rem; }
    .block-container { max-width: 1180px; padding-top: 2.2rem; padding-bottom: 3rem; }

    h1, h2, h3, p, label, [data-testid="stMarkdownContainer"] {
        font-family: 'DM Sans', sans-serif;
    }
    h1, h2, h3 { color: var(--cinema-text); letter-spacing: -.025em; }
    h1 { font-weight: 700; }
    h2, h3 { font-weight: 600; }
    [data-testid="stCaptionContainer"] { color: var(--cinema-muted); }
    /* Scoped selectors prevent Streamlit's Markdown paragraph styles
       from overriding the header's typography. */
    .stApp [data-testid="stMarkdownContainer"] p.brand-wordmark {
        font-family: 'DM Sans', sans-serif !important;
        font-size: clamp(2.35rem, 3.5vw, 3rem) !important;
        font-weight: 700 !important;
        letter-spacing: -0.035em;
        color: #f7f9fc;
        line-height: 1.15;
        margin: 0 !important;
    }
    .brand-wordmark span { color: var(--cinema-blue); }
    .stApp [data-testid="stMarkdownContainer"] p.brand-tagline {
        font-family: 'DM Sans', sans-serif !important;
        color: var(--cinema-muted);
        font-size: 1rem !important;
        line-height: 1.4;
        margin: .35rem 0 0 !important;
    }
    .eyebrow {
        color: var(--cinema-blue);
        text-transform: uppercase;
        font-size: .70rem;
        font-weight: 700;
        letter-spacing: .14em;
        margin-bottom: .35rem;
    }
    .hero-title {
        font-family: 'DM Sans', sans-serif;
        font-size: clamp(1.7rem, 3vw, 2.3rem);
        font-weight: 700;
        line-height: 1.2;
        letter-spacing: -.025em;
        color: #f7f9fc;
        margin: .25rem 0 .5rem 0;
    }

    .hero-copy { color: var(--cinema-muted); font-size: 1rem; max-width: 700px; }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(17, 27, 46, .78);
        border: 1px solid var(--cinema-border);
        border-radius: 16px;
    }
    [data-testid="stVerticalBlockBorderWrapper"] > div { border-radius: 16px; }

    .stButton > button {
        border-radius: 10px;
        border: 1px solid rgba(148, 163, 184, .27);
        min-height: 2.65rem;
        font-weight: 600;
        transition: all .15s ease;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #347dbb, #245b91);
        border: 1px solid #4b91ca;
        color: white;
    }
    .stButton > button:hover { border-color: var(--cinema-blue); color: white; }
    .stButton > button:disabled { opacity: .38; }

    [data-testid="stTextInput"] input,
    [data-testid="stMultiSelect"] [role="combobox"] {
        background: #101a2c;
        border-color: var(--cinema-border);
    }
    [data-testid="stCheckbox"] label { color: #e8edf5; }
    [data-testid="stPills"] button { border-radius: 999px !important; }

    .step-caption {
        color: var(--cinema-muted);
        font-size: .76rem;
        text-align: center;
        margin-top: -.35rem;
    }
    .step-active [data-testid="stButton"] button {
        background: #245b91;
        border-color: #79b8f2;
        color: white;
    }
    .metric-chip {
        display: inline-block;
        padding: .32rem .7rem;
        border-radius: 999px;
        background: rgba(121, 184, 242, .12);
        border: 1px solid rgba(121, 184, 242, .25);
        color: #c5e1fb;
        font-size: .78rem;
        font-weight: 600;
    }
    .movie-title { font-weight: 700; color: #f3f6fb; font-size: 1rem; line-height: 1.3; }
    .movie-meta { color: var(--cinema-muted); font-size: .78rem; line-height: 1.4; }
    .empty-poster {
        aspect-ratio: 2 / 3;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-direction: column;
        gap: .5rem;
        border-radius: 10px;
        background: linear-gradient(145deg, #1c2b42, #101827);
        border: 1px solid var(--cinema-border);
        color: #91a2b9;
        text-align: center;
        padding: .5rem;
        font-size: .8rem;
    }
    div[data-testid="stImage"] img { border-radius: 10px; }
    hr { border-color: var(--cinema-border); }

    @media (max-width: 700px) {
        .block-container { padding-left: 1rem; padding-right: 1rem; }
        .stApp [data-testid="stMarkdownContainer"] p.brand-wordmark {
            font-size: 2.2rem !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Data loading
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_movies() -> pd.DataFrame:
    catalog = pd.read_csv("data/deploy/movie_catalog.csv")
    required = {"movieId", "title", "genres", "rating_count"}
    missing = required - set(catalog.columns)
    if missing:
        raise ValueError(f"Movie catalog is missing required columns: {sorted(missing)}")
    catalog["movieId"] = pd.to_numeric(catalog["movieId"], errors="coerce")
    catalog = catalog.dropna(subset=["movieId"]).copy()
    catalog["movieId"] = catalog["movieId"].astype(int)
    catalog["genres"] = catalog["genres"].fillna("")
    catalog["title"] = catalog["title"].fillna("Unknown title")
    catalog["rating_count"] = pd.to_numeric(catalog["rating_count"], errors="coerce").fillna(0)
    return catalog


try:
    movies = load_movies()
except Exception as exc:
    st.error("Cinematch couldn't load its movie catalog.")
    st.exception(exc)
    st.stop()

movie_ids = set(movies["movieId"].astype(int))
title_map = movies.set_index("movieId")["title"].to_dict()


def get_year(title: str) -> str:
    match = re.search(r"\((\d{4})\)\s*$", str(title))
    return match.group(1) if match else ""


def clean_title(title: str) -> str:
    return re.sub(r"\s*\(\d{4}\)\s*$", "", str(title)).strip()


def render_poster(movie_id: int, title: str, width: int = 220) -> None:
    poster_url = get_poster_url(int(movie_id))
    if poster_url:
        st.image(poster_url, use_container_width=True)
    else:
        st.markdown(
            f'<div class="empty-poster"><span style="font-size:1.7rem">🎬</span>'
            f'<span>{clean_title(title)}</span></div>',
            unsafe_allow_html=True,
        )


def genres_for_movie(value: Any) -> str:
    return " · ".join(g for g in str(value or "").split("|") if g and g != "(no genres listed)")


# -----------------------------------------------------------------------------
# Session state and callbacks
# -----------------------------------------------------------------------------
def initialize_state() -> None:
    defaults = {
        "current_step": 1,
        "active_page": "Discover",
        "saved_genres": [],
        "favorite_ids": [],
        "favorite_search": [],
        "movie_show_count": 12,
        "recommendations": None,
        "feedback": {},
        "watchlist": [],
        "selected_likes": [],
        "recommendation_round": 0,
        "seen_recommendation_ids": [],
        "last_refine_message": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, (list, dict, set)) else value


initialize_state()


def go_to_step(step: int) -> None:
    st.session_state.current_step = step


def set_page(page: str) -> None:
    st.session_state.active_page = page


def sync_feedback_to_watchlist(movie_id: int, widget_key: str) -> None:
    """Apply Watchlist changes immediately when a feedback pill is selected."""
    pill_to_status = {
        "👍 Like": "Like",
        "👎 Dislike": "Dislike",
        "🙈 Not Seen": "Not Seen",
        "📌 Watchlist": "Want to Watch",
    }
    choice = st.session_state.get(widget_key)
    status = pill_to_status.get(choice)

    if status:
        st.session_state.feedback[movie_id] = status
    else:
        st.session_state.feedback.pop(movie_id, None)

    if status == "Want to Watch":
        if movie_id not in st.session_state.watchlist:
            st.session_state.watchlist.append(movie_id)
    else:
        st.session_state.watchlist = [
            mid for mid in st.session_state.watchlist if mid != movie_id
        ]


def sync_search_to_favorites() -> None:
    selected = [int(mid) for mid in st.session_state.get("favorite_search", [])]
    st.session_state.favorite_ids = list(dict.fromkeys(selected))


def toggle_favorite(movie_id: int) -> None:
    selected = list(st.session_state.favorite_ids)
    if movie_id in selected:
        selected.remove(movie_id)
    else:
        selected.append(movie_id)
    st.session_state.favorite_ids = selected
    st.session_state.favorite_search = selected


def remove_from_watchlist(movie_id: int, widget_key: str | None = None) -> None:
    st.session_state.watchlist = [
        mid for mid in st.session_state.watchlist if mid != movie_id
    ]
    if st.session_state.feedback.get(movie_id) == "Want to Watch":
        st.session_state.feedback.pop(movie_id, None)
    if widget_key and widget_key in st.session_state:
        st.session_state[widget_key] = None


def start_recommendations() -> None:
    selected = [int(mid) for mid in st.session_state.favorite_ids if int(mid) in movie_ids]
    if not selected:
        st.session_state.last_refine_message = "Select at least one movie you enjoy to get started."
        return

    with st.spinner("Finding movies that match your taste..."):
        results = recommend_hybrid(
            liked_movies=selected,
            top_n=10,
            selected_genres=st.session_state.saved_genres,
        )

    st.session_state.selected_likes = selected
    st.session_state.feedback = {}
    st.session_state.watchlist = []
    st.session_state.seen_recommendation_ids = []
    st.session_state.recommendation_round = 0
    st.session_state.recommendations = results
    st.session_state.last_refine_message = ""
    st.session_state.current_step = 3


def refine_recommendations() -> None:
    current = st.session_state.recommendations
    if current is None or current.empty:
        st.session_state.last_refine_message = "There are no recommendations to refine yet."
        return

    pill_to_status = {
        "👍 Like": "Like",
        "👎 Dislike": "Dislike",
        "🙈 Not Seen": "Not Seen",
        "📌 Watchlist": "Want to Watch",
    }

    current_ids = [int(mid) for mid in current["movieId"].tolist()]
    for mid in current_ids:
        widget_key = f"feedback_{st.session_state.recommendation_round}_{mid}"
        choice = st.session_state.get(widget_key)
        if choice in pill_to_status:
            status = pill_to_status[choice]
            st.session_state.feedback[mid] = status
            if status == "Want to Watch":
                if mid not in st.session_state.watchlist:
                    st.session_state.watchlist.append(mid)
            else:
                st.session_state.watchlist = [item for item in st.session_state.watchlist if item != mid]

    # Remember the current batch so the same titles do not immediately reappear.
    # Not Seen is neutral: it is not added to positive or negative preferences.
    seen = set(st.session_state.seen_recommendation_ids)
    seen.update(current_ids)
    st.session_state.seen_recommendation_ids = sorted(seen)

    likes = [mid for mid, status in st.session_state.feedback.items() if status == "Like"]
    dislikes = [mid for mid, status in st.session_state.feedback.items() if status == "Dislike"]
    positive_seeds = list(dict.fromkeys(st.session_state.selected_likes + likes))
    positive_seeds = [mid for mid in positive_seeds if mid not in set(dislikes)]

    excluded = set(st.session_state.selected_likes)
    excluded.update(st.session_state.seen_recommendation_ids)
    excluded.update(st.session_state.watchlist)

    with st.spinner("Refreshing your recommendations..."):
        results = recommend_hybrid(
            liked_movies=positive_seeds,
            disliked_movies=dislikes,
            exclude_movies=list(excluded),
            top_n=10,
            selected_genres=st.session_state.saved_genres,
        )


    st.session_state.recommendations = results
    st.session_state.recommendation_round += 1
    st.session_state.last_refine_message = "Your recommendations have been refreshed."


# -----------------------------------------------------------------------------
# About and Watchlist pages
# -----------------------------------------------------------------------------
def render_watchlist_page() -> None:
    st.markdown('<div class="eyebrow">Your saved movies</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">Your Watchlist</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-copy">Keep track of movies you want to watch next.</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    if not st.session_state.watchlist:
        st.info("Your watchlist is empty. Choose “Watchlist” on any recommendation to save it here.")
        return

    watchlist_rows = movies[movies["movieId"].isin(st.session_state.watchlist)].copy()
    watchlist_rows = watchlist_rows.drop_duplicates("movieId")

    st.markdown(f'<span class="metric-chip">{len(watchlist_rows)} saved movie(s)</span>', unsafe_allow_html=True)
    st.write("")

    for _, item in watchlist_rows.iterrows():
        mid = int(item["movieId"])
        title = str(item["title"])
        wl_cols = st.columns([1, 4, 1.2])
        with wl_cols[0]:
            render_poster(mid, title)
        with wl_cols[1]:
            st.markdown(f"**{clean_title(title)}**")
            st.caption(genres_for_movie(item["genres"]))
        with wl_cols[2]:
            active_key = f"feedback_{st.session_state.recommendation_round}_{mid}"
            st.button(
                "Remove",
                key=f"remove_watchlist_page_{mid}",
                on_click=remove_from_watchlist,
                args=(mid, active_key),
                use_container_width=True,
            )

    st.download_button(
        "⬇ Download watchlist as CSV",
        data=watchlist_rows[["movieId", "title", "genres"]].to_csv(index=False).encode("utf-8"),
        file_name="cinematch_watchlist.csv",
        mime="text/csv",
    )


def render_about_page() -> None:
    st.markdown('<div class="eyebrow">Behind the recommendations</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">About Cinematch</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-copy">A more thoughtful way to discover your next favorite movie, '
        'combining movie characteristics, rating patterns, and your feedback.</div>',
        unsafe_allow_html=True,
    )
    st.write("")

    st.markdown("### Our mission")
    st.write(
        "With thousands of movies to choose from, finding something to watch can feel overwhelming. "
        "Cinematch helps make movie discovery easier by using machine learning to connect your favorite "
        "movies with titles you may enjoy."
    )

    st.markdown("### How it works")
    step_cols = st.columns(3)
    steps = [
        ("01 · Choose genres", "Select the genres you are interested in."),
        ("02 · Pick favorites", "Search or browse for movies you have enjoyed."),
        ("03 · Discover", "Explore recommendations and refine them with feedback."),
    ]
    for col, (heading, description) in zip(step_cols, steps):
        with col:
            with st.container(border=True):
                st.markdown(f"**{heading}**")
                st.caption(description)

    st.markdown("### How the recommendation model works")
    st.write(
        "Cinematch uses a hybrid recommendation pipeline. It first combines two similarity methods "
        "to identify candidate movies, then uses an XGBoost model to re-rank those candidates."
    )

    model_cols = st.columns(2)
    with model_cols[0]:
        with st.container(border=True):
            st.markdown("**1. Item-based collaborative filtering (KNN)**")
            st.write(
                "Uses patterns in historical MovieLens ratings to find movies that tend to be rated "
                "similarly by users."
            )
    with model_cols[1]:
        with st.container(border=True):
            st.markdown("**2. Content-based filtering**")
            st.write(
                "Compares movie characteristics using genre information and Tag Genome tag-relevance "
                "features to find movies with similar content."
            )

    st.markdown("**3. Hybrid candidate generation**")
    st.write(
        "The two similarity scores are combined with equal 50/50 weights. This creates a pool of "
        "candidate movies that reflect both rating patterns and movie characteristics."
    )

    st.markdown("**4. XGBoost re-ranking**")
    st.write(
        "An XGBoost classifier then re-ranks candidates using the KNN score, content-based score, "
        "combined hybrid score, movie popularity (log rating count), and the number of favorite "
        "movies supplied as seeds. The current pipeline also applies a penalty based on similarity "
        "to movies the user dislikes."
    )

    st.markdown("### Your feedback helps refine results")
    feedback_cols = st.columns(4)
    feedback_items = [
        ("👍 Like", "Adds a positive preference signal."),
        ("👎 Dislike", "Adds a negative preference signal."),
        ("🙈 Not Seen", "Stays neutral; it is not treated as a like or dislike."),
        ("📌 Watchlist", "Saves a movie for later and excludes it from future batches in this session."),
    ]
    for col, (heading, description) in zip(feedback_cols, feedback_items):
        with col:
            with st.container(border=True):
                st.markdown(f"**{heading}**")
                st.caption(description)

    st.markdown("### Data & technology")
    st.write(
        "The system uses the MovieLens 20M dataset, including movie ratings, genres, and Tag Genome "
        "relevance features. The deployed catalog contains 27,278 movies. Movie posters are retrieved "
        "through the TMDb API."
    )
    st.caption(
        "Built with Python, Streamlit, Pandas, NumPy, SciPy, scikit-learn, XGBoost, and TMDb."
    )

    st.markdown("### Current scope and limitations")
    st.write(
        "Cinematch is an academic prototype, not a production-scale recommendation service. "
        "Its 50/50 similarity weights and XGBoost re-ranking are current model settings, not proof "
        "that the hybrid pipeline outperforms every individual method. The model should be evaluated "
        "with ranking metrics and leakage-aware validation before making performance claims. "
        "Recommendations are also limited to the movies and precomputed similarity data available "
        "in the deployed catalog."
    )

    st.markdown("### Credits")
    st.caption("MovieLens dataset: GroupLens Research · Movie posters and metadata: TMDb")


# -----------------------------------------------------------------------------
# Shared header and step navigation
# -----------------------------------------------------------------------------
header_left, header_right = st.columns([3, 1])
with header_left:
    st.markdown(
        '<p class="brand-wordmark" style="font-size:3rem !important;font-weight:700 !important;">🎬 Cinematch</p>',
        unsafe_allow_html=True,
    )
    st.markdown('<p class="brand-tagline">Discover your next favorite movie.</p>', unsafe_allow_html=True)
with header_right:
    st.markdown("<div style='height:.4rem'></div>", unsafe_allow_html=True)
    st.markdown('<div style="text-align:right"><span class="metric-chip">MOVIE DISCOVERY, PERSONALIZED</span></div>', unsafe_allow_html=True)

page_cols = st.columns([1.2, 1.2, 1.2, 5])
with page_cols[0]:
    st.button(
        "🎬 Discover",
        key="page_discover",
        type="primary" if st.session_state.active_page == "Discover" else "secondary",
        use_container_width=True,
        on_click=set_page,
        args=("Discover",),
    )
with page_cols[1]:
    st.button(
        f"📌 Watchlist ({len(st.session_state.watchlist)})",
        key="page_watchlist",
        type="primary" if st.session_state.active_page == "Watchlist" else "secondary",
        use_container_width=True,
        on_click=set_page,
        args=("Watchlist",),
    )
with page_cols[2]:
    st.button(
        "ⓘ About",
        key="page_about",
        type="primary" if st.session_state.active_page == "About" else "secondary",
        use_container_width=True,
        on_click=set_page,
        args=("About",),
    )

st.write("")
if st.session_state.active_page == "Watchlist":
    render_watchlist_page()
    st.stop()
elif st.session_state.active_page == "About":
    render_about_page()
    st.stop()

step_labels = ["01  Genres", "02  Movies", "03  For You"]
step_help = ["Choose what you enjoy", "Pick movies you love", "Explore your matches"]
nav_cols = st.columns(3, gap="small")
for index, (label, help_text) in enumerate(zip(step_labels, step_help), start=1):
    allowed = (
        index == 1
        or (index == 2 and bool(st.session_state.saved_genres))
        or (index == 3 and st.session_state.recommendations is not None)
    )
    with nav_cols[index - 1]:
        if st.button(
            label,
            key=f"step_nav_{index}",
            type="primary" if st.session_state.current_step == index else "secondary",
            disabled=not allowed,
            use_container_width=True,
        ):
            go_to_step(index)
            st.rerun()
        st.markdown(f'<div class="step-caption">{help_text}</div>', unsafe_allow_html=True)

st.divider()


# -----------------------------------------------------------------------------
# STEP 1 — Genre selection
# -----------------------------------------------------------------------------
if st.session_state.current_step == 1:
    st.markdown('<div class="eyebrow">Step 1 of 3 · Your taste</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">What do you feel like watching?</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-copy">Start with the genres you gravitate toward. Choose as many as you like.</div>', unsafe_allow_html=True)
    st.write("")

    all_genres = sorted({
        genre
        for value in movies["genres"].fillna("")
        for genre in str(value).split("|")
        if genre and genre != "(no genres listed)"
    })

    selected_genres: list[str] = []
    genre_cols = st.columns(4, gap="medium")
    for index, genre in enumerate(all_genres):
        key = f"genre_{genre}"
        if key not in st.session_state:
            st.session_state[key] = genre in st.session_state.saved_genres
        with genre_cols[index % 4]:
            if st.checkbox(genre, key=key):
                selected_genres.append(genre)

    st.session_state.saved_genres = selected_genres
    st.write("")
    st.markdown(f'<span class="metric-chip">{len(selected_genres)} genres selected</span>', unsafe_allow_html=True)
    st.write("")
    if st.button("Continue to movie selection  →", type="primary", use_container_width=True):
        if selected_genres:
            st.session_state.current_step = 2
            st.rerun()
        else:
            st.warning("Choose at least one genre to continue.")


# -----------------------------------------------------------------------------
# STEP 2 — Favorite movie selection
# -----------------------------------------------------------------------------
elif st.session_state.current_step == 2:
    st.markdown('<div class="eyebrow">Step 2 of 3 · Your favorites</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">Which movies have you enjoyed?</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-copy">Select movies you like to get personalized recommendations.</div>', unsafe_allow_html=True)
    st.write("")

    # Keep the search control and browse buttons synchronized through callbacks.
    if "favorite_search" not in st.session_state:
        st.session_state.favorite_search = list(st.session_state.favorite_ids)
    st.multiselect(
        "Search movies by title",
        options=sorted(movie_ids),
        key="favorite_search",
        format_func=lambda mid: title_map.get(int(mid), str(mid)),
        placeholder="Start typing a title — e.g. The Matrix or Toy Story",
        help="Selected titles are treated as movies you have watched and enjoyed.",
        on_change=sync_search_to_favorites,
    )

    selected_count = len(st.session_state.favorite_ids)
    st.markdown(f'<span class="metric-chip">{selected_count} favorite movie(s) selected</span>', unsafe_allow_html=True)
    st.write("")

    selected_genres = set(st.session_state.saved_genres)
    browse = movies[
        movies["genres"].apply(lambda value: bool(set(str(value).split("|")) & selected_genres))
    ].copy()
    browse = browse.sort_values("rating_count", ascending=False)
    show_count = min(st.session_state.movie_show_count, len(browse))
    st.markdown("#### Popular picks in your genres")
    st.caption(f"Showing {show_count} of {len(browse)} titles, ordered by number of ratings.")

    visible = browse.head(show_count)
    card_cols = st.columns(3, gap="medium")
    for index, (_, movie) in enumerate(visible.iterrows()):
        mid = int(movie["movieId"])
        title = str(movie["title"])
        is_selected = mid in st.session_state.favorite_ids
        with card_cols[index % 3]:
            with st.container(border=True):
                render_poster(mid, title)
                st.markdown(f'<div class="movie-title">{clean_title(title)}</div>', unsafe_allow_html=True)
                year = get_year(title)
                genre_text = genres_for_movie(movie["genres"])
                st.markdown(
                    f'<div class="movie-meta">{year + " · " if year else ""}{genre_text}</div>',
                    unsafe_allow_html=True,
                )
                st.write("")
                st.button(
                    "✓ Added to favorites" if is_selected else "+ Add to favorites",
                    key=f"toggle_favorite_{mid}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True,
                    on_click=toggle_favorite,
                    args=(mid,),
                )

    if show_count < len(browse):
        if st.button("Show more movies", use_container_width=True):
            st.session_state.movie_show_count += 12
            st.rerun()

    st.divider()
    back_col, next_col = st.columns(2)
    with back_col:
        if st.button("← Back to genres", use_container_width=True):
            st.session_state.current_step = 1
            st.rerun()
    with next_col:
        if st.button("Get my recommendations  →", type="primary", use_container_width=True):
            if not st.session_state.favorite_ids:
                st.warning("Add at least one favorite movie first.")
            else:
                start_recommendations()
                st.rerun()


# -----------------------------------------------------------------------------
# STEP 3 — Recommendations and iterative feedback
# -----------------------------------------------------------------------------
elif st.session_state.current_step == 3:
    st.markdown('<div class="eyebrow">Step 3 of 3 · Made for you</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">Recommended For You</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-copy">Recommendations based on your favorite movies.</div>', unsafe_allow_html=True)
    st.write("")

    recommendations = st.session_state.recommendations
    if st.session_state.last_refine_message:
        st.success(st.session_state.last_refine_message)
        st.session_state.last_refine_message = ""

    if recommendations is None or recommendations.empty:
        st.info("We couldn't find more recommendations from this set of preferences. Try adding different favorite movies.")
        if st.button("← Back to movie selection", type="primary"):
            st.session_state.current_step = 2
            st.rerun()
    else:
        pill_options = ["👍 Like", "👎 Dislike", "🙈 Not Seen", "📌 Watchlist"]
        st.markdown("#### Your Recommendations")
        st.caption("Like, dislike, or save movies to refine your recommendations.")

        round_number = int(st.session_state.recommendation_round)
        rec_cols = st.columns(2, gap="medium")
        for rank, (_, movie) in enumerate(recommendations.iterrows(), start=1):
            mid = int(movie["movieId"])
            title = str(movie["title"])
            widget_key = f"feedback_{round_number}_{mid}"
            previous_status = st.session_state.feedback.get(mid)
            status_to_pill = {
                "Like": "👍 Like",
                "Dislike": "👎 Dislike",
                "Not Seen": "🙈 Not Seen",
                "Want to Watch": "📌 Watchlist",
            }
            if widget_key not in st.session_state:
                st.session_state[widget_key] = status_to_pill.get(previous_status)

            with rec_cols[(rank - 1) % 2]:
                with st.container(border=True):
                    poster_col, detail_col = st.columns([1, 2.15], gap="medium")
                    with poster_col:
                        render_poster(mid, title)
                    with detail_col:
                        year = get_year(title)
                        st.markdown(f'<div class="movie-title">{rank}. {clean_title(title)}</div>', unsafe_allow_html=True)
                        st.markdown(
                            f'<div class="movie-meta">{year + " · " if year else ""}{genres_for_movie(movie.get("genres", ""))}</div>',
                            unsafe_allow_html=True,
                        )
                        st.write("")
                        if "genre_match_count" in movie.index:
                            matched = int(movie.get("genre_match_count", 0))
                            total = len(st.session_state.saved_genres)
                            if matched:
                                st.caption(f"Matches {matched} of your {total} selected genres")

                    # Feedback is saved immediately, so the Watchlist is available
                    # without requiring the user to refine recommendations.
                    st.pills(
                        "Your feedback",
                        options=pill_options,
                        selection_mode="single",
                        key=widget_key,
                        label_visibility="collapsed",
                        on_change=sync_feedback_to_watchlist,
                        args=(mid, widget_key),
                    )
    

        st.divider()
        left_action, right_action = st.columns([1, 1.5])
        with left_action:
            if st.button("← Change my movie picks", use_container_width=True):
                st.session_state.current_step = 2
                st.rerun()
        with right_action:
            if st.button("Refine my recommendations  ↻", type="primary", use_container_width=True):
                refine_recommendations()
                st.rerun()

    # Keep the Watchlist discoverable even before the user saves a movie.
    st.write("")
    with st.expander(
        f"📌 Your watchlist · {len(st.session_state.watchlist)} movie(s)",
        expanded=bool(st.session_state.watchlist),
    ):
        if not st.session_state.watchlist:
            st.caption("Your watchlist is empty. Choose “📌 Watchlist” on a recommendation to save a movie.")
        else:
            watchlist_rows = movies[movies["movieId"].isin(st.session_state.watchlist)]
            for _, item in watchlist_rows.iterrows():
                mid = int(item["movieId"])
                title = str(item["title"])
                wl_cols = st.columns([1, 4, 1.2])
                with wl_cols[0]:
                    render_poster(mid, title)
                with wl_cols[1]:
                    st.markdown(f"**{clean_title(title)}**")
                    st.caption(genres_for_movie(item["genres"]))
                with wl_cols[2]:
                    active_key = f"feedback_{st.session_state.recommendation_round}_{mid}"
                    st.button(
                        "Remove",
                        key=f"remove_watchlist_{mid}",
                        on_click=remove_from_watchlist,
                        args=(mid, active_key),
                        use_container_width=True,
                    )

            watchlist_df = watchlist_rows[["movieId", "title", "genres"]].copy()
            st.download_button(
                "⬇ Download watchlist as CSV",
                data=watchlist_df.to_csv(index=False).encode("utf-8"),
                file_name="cinematch_watchlist.csv",
                mime="text/csv",
            )


# -----------------------------------------------------------------------------
# Footer
# -----------------------------------------------------------------------------
st.write("")
st.divider()
st.markdown(
    '<div style="text-align:center;color:#8392a8;font-size:.76rem">'
    'CINEMATCH · Personalized movie discovery · Powered by a hybrid recommendation model'
    '</div>',
    unsafe_allow_html=True,
)