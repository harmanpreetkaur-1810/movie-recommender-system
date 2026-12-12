import streamlit as st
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

st.title('Movie Recommender System')

selected_movie_name = st.selectbox(
    'Select a movie',
    movies['title'].values)

if st.button('Recommend'):
    names, posters = recommend(selected_movie_name)

    cols = st.columns(5)

    for col, name, poster in zip(cols, names, posters):
        with col:
            st.image(poster, width=150)
            st.caption(name)