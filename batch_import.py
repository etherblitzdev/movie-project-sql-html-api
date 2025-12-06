# batch_import.py
import os
import requests
from termcolor import colored
import movie_storage_sql as storage  # reuse your existing DB functions

# set environment variable once in your $SHELL
# export OMDB_API_KEY=your_real_key # in shell prior to execution of script
# or add to .env file: # sign up and replace with OMDb API key https://www.omdbapi.com/apikey.aspx
OMDB_API_KEY = os.getenv("OMDB_API_KEY")
OMDB_API_URL = "https://www.omdbapi.com/"
OMDB_POSTER_URL = "https://img.omdbapi.com/"


def fetch_and_store_movie(title):
    """Fetch movie details from OMDb and store in DB."""
    try:
        response = requests.get(
            OMDB_API_URL, params={"apikey": OMDB_API_KEY, "t": title}
        )
        response.raise_for_status()
        data = response.json()

        if data.get("Response") == "False":
            print(colored(f"Movie '{title}' not found in OMDb.", "red"))
            return

        movie_title = data.get("Title")
        year = int(data.get("Year", 0))
        rating = (
            float(data.get("imdbRating", 0.0))
            if data.get("imdbRating") != "N/A"
            else 0.0
        )
        imdb_id = data.get("imdbID")
        poster_url = f"{OMDB_POSTER_URL}?apikey={OMDB_API_KEY}&i={imdb_id}"

        storage.add_movie(movie_title, year, rating, poster_url)
        print(
            colored(
                f"Movie '{movie_title}' added with rating {rating} and poster {poster_url}",
                "green",
            )
        )

    except requests.exceptions.RequestException as e:
        print(colored(f"Error accessing OMDb API: {e}", "red"))


def bulk_import():
    """Batch import a list of movies into the DB."""
    movies_to_add = [
        # 9–10 range (critically acclaimed classics)
        "The Shawshank Redemption",
        "The Godfather",
        "The Dark Knight",
        "The Godfather Part II",
        "12 Angry Men",
        "Schindler's List",
        "The Lord of the Rings: The Return of the King",
        "Pulp Fiction",
        "The Good, the Bad and the Ugly",
        "Fight Club",
        # 8–9 range (popular modern hits)
        "Inception",
        "The Matrix",
        "Interstellar",
        "Forrest Gump",
        "The Silence of the Lambs",
        "Se7en",
        "Saving Private Ryan",
        "The Green Mile",
        "Gladiator",
        "The Prestige",
        # 7–8 range (solid crowd favorites)
        "Blade Runner 2049",
        "The Departed",
        "Whiplash",
        "Django Unchained",
        "The Wolf of Wall Street",
        "Mad Max: Fury Road",
        "Shutter Island",
        "The Truman Show",
        "Catch Me If You Can",
        "The Social Network",
        # 6–7 range (mixed reviews, cult favorites)
        "Tenet",
        "The Hunger Games",
        "Doctor Strange",
        "Thor",
        "Iron Man 2",
        "Man of Steel",
        "Suicide Squad",
        "The Amazing Spider-Man",
        "Pacific Rim",
        "Tron: Legacy",
        # 5–6 range (average, divisive films)
        "Transformers: Age of Extinction",
        "Batman v Superman: Dawn of Justice",
        "Justice League",
        "The Da Vinci Code",
        "Angels & Demons",
        "The Twilight Saga: Eclipse",
        "The Twilight Saga: Breaking Dawn Part 1",
        "The Twilight Saga: Breaking Dawn Part 2",
        "The Divergent Series: Insurgent",
        "The Divergent Series: Allegiant",
        # 4–5 range (poorly received blockbusters)
        "Catwoman",
        "Green Lantern",
        "Fantastic Four",
        "Fantastic Four: Rise of the Silver Surfer",
        "X-Men Origins: Wolverine",
        "The Last Airbender",
        "Eragon",
        "Percy Jackson & the Olympians: The Lightning Thief",
        "Percy Jackson: Sea of Monsters",
        "Mortal Kombat: Annihilation",
        # 3–4 range (notorious flops)
        "Battlefield Earth",
        "Dragonball Evolution",
        "Superman IV: The Quest for Peace",
        "Street Fighter",
        "Double Dragon",
        "House of the Dead",
        "Alone in the Dark",
        "BloodRayne",
        "Doom",
        "Resident Evil: Apocalypse",
        # 2–3 range (widely panned)
        "Movie 43",
        "Epic Movie",
        "Disaster Movie",
        "Meet the Spartans",
        "Date Movie",
        "Son of the Mask",
        "The Love Guru",
        "Norbit",
        "Jack and Jill",
        "Gigli",
        # 1–2 range (bottom of the barrel)
        "Birdemic: Shock and Terror",
        "Troll 2",
        "Manos: The Hands of Fate",
        "Plan 9 from Outer Space",
        "The Room",
        "Samurai Cop",
        "Cool Cat Saves the Kids",
        "Foodfight!",
        "Cats",
        "Jaws: The Revenge",
    ]

    for title in movies_to_add:
        fetch_and_store_movie(title.strip())


if __name__ == "__main__":
    bulk_import()
