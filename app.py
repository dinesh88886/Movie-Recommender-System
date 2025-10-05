import streamlit as st
import pickle
import requests
import time


# ----------------- Load Movie Data -----------------
try:
    movies = pickle.load(open("movies_list.pkl", 'rb'))
    similarity = pickle.load(open("similarity.pkl", 'rb'))
    movies_list = movies['title'].values
except FileNotFoundError:
    st.error("Model files not found. Please ensure 'movies_list.pkl' and 'similarity.pkl' are in the same directory.")
    st.stop()

# ----------------- App Title -----------------
st.header("🎬 Movie Recommender System")

selectvalue = st.selectbox("Select a movie from the dropdown", movies_list)

# ----------------- Fetch Poster Function -----------------
def fetch_poster(movie_id, retries=3, delay=1):
    """Fetch movie poster from TMDb API with retry and error handling"""
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=da48621debb1df66d5393f9b77735788&language=en-US"
    for attempt in range(retries):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            poster_path = data.get('poster_path')
            if poster_path:
                return "https://image.tmdb.org/t/p/w500/" + poster_path
            else:
                return "https://via.placeholder.com/500x750?text=No+Poster"
        except requests.exceptions.RequestException:
            if attempt < retries - 1:
                time.sleep(delay)
                continue
            return "https://via.placeholder.com/500x750?text=Error"

# ----------------- Recommendation Function -----------------
def recommend(movie):
    """Return top 5 similar movies and their posters"""
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    
    recommended_movies = []
    recommended_posters = []
    
    for i in distances[1:6]:
        movie_id = movies.iloc[i[0]].id
        movie_title = movies.iloc[i[0]].title
        recommended_movies.append(movie_title)
        poster_url = fetch_poster(movie_id)
        recommended_posters.append(poster_url)
        time.sleep(0.5)  # avoid hitting API too fast

    return recommended_movies, recommended_posters

# ----------------- Display Recommendations -----------------
if st.button("Show Recommendations"):
    movie_names, movie_posters = recommend(selectvalue)
    
    if movie_names:
        cols = st.columns(5)
        for i, col in enumerate(cols):
            with col:
                st.text(movie_names[i])
                st.image(movie_posters[i], use_container_width=True)
    else:
        st.warning("⚠️ Could not find recommendations.")
