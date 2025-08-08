import requests

def get_tmdb_details(query, api_key):
    url = f"https://api.themoviedb.org/3/search/multi?query={query}&api_key={api_key}&language=en-US"
    response = requests.get(url)
    if response.status_code != 200:
        return None
    results = response.json().get("results", [])
    if not results:
        return None

    # Pick the most relevant result
    result = results[0]
    media_type = result.get("media_type")
    tmdb_id = result.get("id")

    # Get detailed info
    details_url = f"https://api.themoviedb.org/3/{media_type}/{tmdb_id}?api_key={api_key}&language=en-US"
    details = requests.get(details_url).json()

    title = details.get("title") or details.get("name")
    year = details.get("release_date", "0000")[:4] if "release_date" in details else details.get("first_air_date", "")[:4]
    overview = details.get("overview", "No plot found")
    poster = f"https://image.tmdb.org/t/p/w500{details['poster_path']}" if details.get("poster_path") else None
    rating = details.get("vote_average", 0)
    genres = [g["name"] for g in details.get("genres", [])]
    runtime = details.get("runtime") or details.get("episode_run_time", [0])[0]

    return {
        "title": title,
        "year": year,
        "overview": overview[:500],
        "poster": poster,
        "rating": rating,
        "genres": ", ".join(genres),
        "runtime": runtime,
    }
