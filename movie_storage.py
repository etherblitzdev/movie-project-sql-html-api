"""
movie_storage.py

Provides functions to manage a movie database stored in a JSON file.
Includes operations to add, delete, update, and retrieve movies.
"""

import json
import os

MOVIE_FILE = "movies.json"


def get_movies():
    """
    Loads and returns the movies dictionary from the JSON file.
    If the file doesn't exist, returns an empty dictionary.
    """
    if not os.path.exists(MOVIE_FILE):
        return {}

    with open(MOVIE_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_movies(movies):
    """
    Saves the movies dictionary to the JSON file.
    """
    with open(MOVIE_FILE, "w", encoding="utf-8") as f:
        json.dump(movies, f, indent=4)


def add_movie(title, year, rating):
    """
    Adds a movie to the database and saves it.
    """
    movies = get_movies()
    movies[title] = {"year": year, "rating": rating}
    save_movies(movies)


def delete_movie(title):
    """
    Deletes a movie from the database and saves it.
    """
    movies = get_movies()
    if title in movies:
        del movies[title]
        save_movies(movies)


def update_movie(title, rating):
    """
    Updates a movie's rating and saves it.
    """
    movies = get_movies()
    if title in movies:
        movies[title]["rating"] = rating
        save_movies(movies)
