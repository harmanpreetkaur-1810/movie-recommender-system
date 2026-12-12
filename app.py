import streamlit as st
st.set_page_config(
    page_title="Movie Recommender", page_icon="🎬", layout="wide"
)

st.markdown(
    """
<style>
    /* Dark Cinema Background */
    .stApp {
        background: radial-gradient(circle at top, #1b2238 0%, #0b0e17 65%, #06080f 100%);
        color: #ffffff;
    }

    /* Main Title Styling */
    .main-title {
        text-align: center;
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ff4b4b, #ff9f43);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        text-align: center;
        color: #a8b2d1;
        font-size: 1.05rem;
        margin-bottom: 2rem;
    }

    /* Selectbox Label */
    label[data-testid="stWidgetLabel"] p {
        color: #e2e8f0 !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
    }

    /* Button Styling */
    div.stButton > button {
        background: linear-gradient(90deg, #e50914, #ff4b2b);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 1.8rem;
        font-size: 1.05rem;
        font-weight: 700;
        box-shadow: 0 4px 15px rgba(229, 9, 20, 0.4);
        transition: all 0.25s ease;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 22px rgba(229, 9, 20, 0.65);
        color: white;
    }

    /* Movie Card & Poster Styling */
    .movie-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 14px;
        padding: 10px;
        text-align: center;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
        margin-bottom: 12px;
    }
    .movie-card:hover {
        transform: translateY(-6px);
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.6);
        border-color: rgba(255, 75, 75, 0.5);
    }
    .movie-card img {
        width: 100%;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .movie-title {
        font-size: 0.98rem;
        font-weight: 600;
        color: #f8fafc;
        min-height: 44px;
        display: flex;
        align-items: center;
        justify-content: center;
    }
</style>
""",
    unsafe_allow_html=True,
)
import pickle
import pandas as pd
import requests

API_KEY = '93dccb9cc86a1d8e29119b06c435bfa6'

def fetch_poster(movie_id):
    url = 'https://api.themoviedb.org/3/movie/{}?api_key={}'.format(movie_id, API_KEY)
    for _ in range(3):
        try:
            response = requests.get(url, timeout=10)
            data = response.json()
            poster_path = data.get('poster_path')
            if poster_path:
                return "https://image.tmdb.org/t/p/w500/" + poster_path
            break
        except requests.exceptions.RequestException:
            continue
    return "https://placehold.co/500x750?text=No+Poster"

def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_movies_posters = []
    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_movies_posters.append(fetch_poster(movie_id))
    return recommended_movies, recommended_movies_posters

movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

import glob
import os

@st.cache_resource
def get_similarity():
  parts = sorted(
      glob.glob("similarity_parts/part_*.bin"),
      key=lambda x: int(os.path.basename(x).split("_")[1].split(".")[0]),
  )
  raw = bytearray()
  for p in parts:
    with open(p, "rb") as f:
      raw.extend(f.read())
  return pickle.loads(bytes(raw))

similarity = get_similarity()

st.markdown(
    '<div class="main-title">🎬 Movie Recommender System</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-title">Apni pasandida movie chunein aur usse milti-julti'
    " top 5 movies dekhein</div>",
    unsafe_allow_html=True,
)

selected_movie_name = st.selectbox(
    'Select a movie',
    movies['title'].values)

if st.button('Recommend'):
    names, posters = recommend(selected_movie_name)

    if st.button("✨ Recommend Movies"):
        with st.spinner("Best recommendations dhundh rahe hain..."):
            names, posters = recommend(selected_movie_name)

        st.markdown("### 🔥 Top 5 Recommended Movies")
        cols = st.columns(5, gap="medium")
        for idx, col in enumerate(cols):
            with col:
                st.markdown(
                    f"""
                    <div class="movie-card">
                        <img src="{posters[idx]}" alt="{names[idx]}">
                        <div class="movie-title">{names[idx]}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )