import time
import streamlit as st
import pickle
import pandas as pd
import requests

API_KEY = st.secrets["TMDB_API_KEY"]
PLACEHOLDER = "https://placehold.co/500x750?text=No+Poster"

session = requests.Session()


@st.cache_data(show_spinner=False)
def fetch_poster_cached(movie_id):
    # Raises on failure, so failed lookups are NOT cached
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    params = {"api_key": API_KEY, "language": "en-US"}
    last_error = None
    for attempt in range(3):
        try:
            response = session.get(url, params=params, timeout=15)
            response.raise_for_status()
            poster_path = response.json().get("poster_path")
            if poster_path:
                return "https://image.tmdb.org/t/p/w500" + poster_path
            return PLACEHOLDER  # movie truly has no poster, safe to cache
        except requests.exceptions.RequestException as e:
            last_error = e
            print(f"TMDB error (movie {movie_id}, attempt {attempt + 1}):", e)
            time.sleep(1)
    raise RuntimeError(f"Could not fetch poster for {movie_id}: {last_error}")


def fetch_poster(movie_id):
    try:
        return fetch_poster_cached(movie_id)
    except RuntimeError:
        return PLACEHOLDER


def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_posters = []
    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_posters.append(fetch_poster(movie_id))
    return recommended_movies, recommended_posters


movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity_full.pkl', 'rb'))

st.title('Movie Recommendation System')
selected_movie_name = st.selectbox(
    'Select a movie to recommend',
    movies['title'].values
)

if st.button('Recommend'):
    with st.spinner("Fetching posters..."):
        names, posters = recommend(selected_movie_name)

    cols = st.columns(5)
    for col, name, poster in zip(cols, names, posters):
        with col:
            st.image(poster, use_container_width=True)
            st.caption(name)