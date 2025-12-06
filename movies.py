"""
Movies Database CLI Application (SQL Version, Poster-Ready)

Provides functionality to manage a movie collection including
listing, adding, deleting, updating, statistics, and visualization.
Uses SQLite via SQLAlchemy for persistent storage.
"""

import os
import random
import requests
import statistics
import difflib
import matplotlib.pyplot as plt
from termcolor import colored
import movie_storage_sql as storage
from movie_storage_sql import add_movie  # <-- import storage function

# set environment variable once in your shell
# export OMDB_API_KEY=your_real_key # in $SHELL prior to execution of script
# or add to .env file: # sign up and replace with OMDb API key https://www.omdbapi.com/apikey.aspx
OMDB_API_KEY = os.getenv("OMDB_API_KEY")
OMDB_API_URL = "https://www.omdbapi.com/"
OMDB_POSTER_URL = "https://img.omdbapi.com/"


def print_menu():
    print(colored("\n********** Movies Database **********", "cyan"))
    print("0. Exit")
    print("1. List movies")
    print("2. Add movie (OMDb)")
    print("3. Delete movie")
    print("4. Update movie")
    print("5. Stats")
    print("6. Random movie")
    print("7. Search movie")
    print("8. Movies sorted by rating")
    print("9. Create Rating Histogram")
    print("10. Movies sorted by year")
    print("11. Filter movies by minimum rating")
    print("12. Generate website")


def command_list_movies():
    movies = storage.list_movies()
    print(f"{len(movies)} movies in total")
    for name, info in movies.items():
        poster = f" | Poster: {info['poster_url']}" if info.get("poster_url") else ""
        print(f"{name} ({info['year']}): {info['rating']}{poster}")


def command_add_movie():
    title = input(colored("Enter movie title: ", "yellow")).strip()
    if not title:
        print(colored("Movie title cannot be empty.", "red"))
        return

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

        add_movie(movie_title, year, rating, poster_url)
        print(
            colored(
                f"Movie '{movie_title}' added with rating {rating} and poster {poster_url}",
                "green",
            )
        )

    except requests.exceptions.RequestException as e:
        print(colored(f"Error accessing OMDb API: {e}", "red"))


def command_delete_movie():
    name = input(colored("Enter movie name to delete: ", "yellow")).strip()
    if not name:
        print(colored("Movie name cannot be empty.", "red"))
        return
    storage.delete_movie(name)


def command_update_movie():
    name = input(colored("Enter movie name to update: ", "yellow")).strip()
    if not name:
        print(colored("Movie name cannot be empty.", "red"))
        return
    while True:
        rating_input = input(colored("Enter new rating: ", "yellow")).strip()
        try:
            rating = float(rating_input)
            break
        except ValueError:
            print(colored("Please enter a valid rating (e.g., 7.2).", "red"))
    storage.update_movie(name, rating)


def command_show_stats():
    movies = storage.list_movies()
    if not movies:
        print(colored("No movies available to analyze.", "red"))
        return
    ratings = [info["rating"] for info in movies.values()]
    avg = statistics.mean(ratings)
    med = statistics.median(ratings)
    max_rating = max(ratings)
    min_rating = min(ratings)
    best = [name for name, info in movies.items() if info["rating"] == max_rating]
    worst = [name for name, info in movies.items() if info["rating"] == min_rating]
    print(f"Average rating: {avg:.2f}")
    print(f"Median rating: {med:.2f}")
    print("Best movie(s):")
    for name in best:
        print(f"  {name}: {max_rating}")
    print("Worst movie(s):")
    for name in worst:
        print(f"  {name}: {min_rating}")


def command_random_movie():
    movies = storage.list_movies()
    if not movies:
        print(colored("No movies available.", "red"))
        return
    name = random.choice(list(movies.keys()))
    print(f"{name}: {movies[name]}")


def command_search_movie():
    movies = storage.list_movies()
    query = input(colored("Enter part of movie name: ", "yellow")).strip().lower()
    if not query:
        print(colored("Search query cannot be empty.", "red"))
        return
    found = {name: info for name, info in movies.items() if query in name.lower()}
    if found:
        for name, info in found.items():
            poster = f" | Poster: {info['poster']}" if info.get("poster") else ""
            print(f"{name} ({info['year']}): {info['rating']}{poster}")
    else:
        print(colored(f'The movie "{query}" does not exist.', "red"))
        suggestions = difflib.get_close_matches(query, movies.keys(), n=3, cutoff=0.5)
        if suggestions:
            print("Did you mean:")
            for suggestion in suggestions:
                print(f"  {suggestion}")


def command_sort_movies_by_rating():
    movies = storage.list_movies()
    if not movies:
        print(colored("No movies to sort.", "red"))
        return
    sorted_movies = sorted(movies.items(), key=lambda x: x[1]["rating"], reverse=True)
    for name, info in sorted_movies:
        print(f"{name} ({info['year']}): {info['rating']}")


def command_sort_movies_by_year():
    movies = storage.list_movies()
    if not movies:
        print(colored("No movies to sort.", "red"))
        return
    while True:
        order = (
            input(colored("Do you want the latest movies first? (Y/N): ", "yellow"))
            .strip()
            .lower()
        )
        if order in ("y", "n"):
            break
        print(colored("Please enter Y or N.", "red"))
    reverse = order == "y"
    sorted_movies = sorted(movies.items(), key=lambda x: x[1]["year"], reverse=reverse)
    for name, info in sorted_movies:
        print(f"{name} ({info['year']}): {info['rating']}")


def command_filter_movies():
    movies = storage.list_movies()
    if not movies:
        print(colored("No movies available to filter.", "red"))
        return
    min_rating_input = input(
        colored("Enter minimum rating (leave blank for no filter): ", "yellow")
    ).strip()
    try:
        min_rating = float(min_rating_input) if min_rating_input else None
    except ValueError:
        print(colored("Invalid rating input. Please enter a number.", "red"))
        return
    filtered = {
        name: info
        for name, info in movies.items()
        if min_rating is None or info["rating"] >= min_rating
    }
    if filtered:
        for name, info in filtered.items():
            print(f"{name} ({info['year']}): {info['rating']}")
    else:
        print(colored("No movies match the filter criteria.", "red"))


def command_create_histogram():
    movies = storage.list_movies()
    if not movies:
        print(colored("No movies available to generate histogram.", "red"))
        return
    filename = input(
        colored("Enter filename to save histogram (e.g., ratings.png): ", "yellow")
    ).strip()
    if not filename:
        print(colored("Filename cannot be empty.", "red"))
        return
    ratings = [info["rating"] for info in movies.values()]
    plt.hist(ratings, bins=10, edgecolor="black")
    plt.title("Movie Ratings Histogram")
    plt.xlabel("Rating")
    plt.ylabel("Frequency")
    plt.savefig(filename)
    print(colored(f"Histogram saved to {filename}", "green"))


def command_generate_website():
    """Generate a static website with movie grid."""
    movies = storage.list_movies()
    if not movies:
        print(colored("No movies available to generate website.", "red"))
        return

    template_path = os.path.join("_static", "index_template.html")
    output_path = os.path.join("_static", "index.html")

    try:
        with open(template_path, "r", encoding="utf-8") as f:
            template = f.read()
    except FileNotFoundError:
        print(colored("Template file not found in _static directory.", "red"))
        return

    # Build movie grid HTML
    movie_items = []
    for name, info in movies.items():
        poster_url = info.get("poster_url") or ""
        movie_items.append(
            f"""
        <li>
            <div class="movie">
                <img class="movie-poster" src="{poster_url}" alt="{name} poster"/>
                <div class="movie-title">{name}</div>
                <div class="movie-year">{info['year']}</div>
                <div class="movie-rating">⭐ {info['rating']}</div>
            </div>
        </li>
        """
        )

    movie_grid_html = "\n".join(movie_items)

    # Replace placeholders
    html_content = template.replace("__TEMPLATE_TITLE__", "My Movie App")
    html_content = html_content.replace("__TEMPLATE_MOVIE_GRID__", movie_grid_html)

    # Write output
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(colored("Website was generated successfully.", "green"))


def main():
    actions = {
        "1": command_list_movies,
        "2": command_add_movie,
        "3": command_delete_movie,
        "4": command_update_movie,
        "5": command_show_stats,
        "6": command_random_movie,
        "7": command_search_movie,
        "8": command_sort_movies_by_rating,
        "9": command_create_histogram,
        "10": command_sort_movies_by_year,
        "11": command_filter_movies,
        "12": command_generate_website,
    }
    while True:
        print_menu()
        choice = input(colored("Enter choice (0-12): ", "yellow"))
        if choice == "0":
            print(colored("Bye!", "cyan"))
            break
        if choice in actions:
            actions[choice]()
        else:
            print(
                colored(
                    "Invalid choice. Please enter a number between 0 and 12.", "red"
                )
            )


if __name__ == "__main__":
    main()
