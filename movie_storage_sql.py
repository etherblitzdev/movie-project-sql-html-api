import os
from sqlalchemy import create_engine, text

# -------------------------------
# Configurable DB Path Management
# -------------------------------

# Default DB filename (project-local)
DEFAULT_DB_FILENAME = "movies.db"

# Allow override via environment variable
DB_PATH = os.getenv("MOVIES_DB_PATH", DEFAULT_DB_FILENAME)

# Ensure path is absolute and portable
DB_PATH_ABS = os.path.abspath(DB_PATH)

# Build SQLAlchemy URL
DB_URL = f"sqlite:///{DB_PATH_ABS}"

# Create the engine
engine = create_engine(DB_URL, echo=True)

print("Using database:", DB_URL)

# -------------------------------
# Schema Management (self-healing)
# -------------------------------

with engine.connect() as connection:
    # Create table if not exists
    connection.execute(
        text(
            """
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE NOT NULL,
            year INTEGER NOT NULL,
            rating REAL NOT NULL,
            poster_url TEXT
        )
    """
        )
    )
    connection.commit()

    # Ensure poster_url column exists (self-healing migration)
    result = connection.execute(text("PRAGMA table_info(movies)"))
    columns = [row[1] for row in result.fetchall()]
    if "poster_url" not in columns:
        connection.execute(text("ALTER TABLE movies ADD COLUMN poster_url TEXT"))
        connection.commit()


# -------------------------------
# CRUD Operations
# -------------------------------


def list_movies():
    """Retrieve all movies from the database."""
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT title, year, rating, poster_url FROM movies")
        )
        movies = result.fetchall()
    return {
        row[0]: {"year": row[1], "rating": row[2], "poster_url": row[3]}
        for row in movies
    }


def add_movie(title, year, rating, poster_url=None):
    """Add a new movie to the database (poster-aware)."""
    with engine.connect() as connection:
        try:
            connection.execute(
                text(
                    "INSERT INTO movies (title, year, rating, poster_url) VALUES (:title, :year, :rating, :poster_url)"
                ),
                {
                    "title": title,
                    "year": year,
                    "rating": rating,
                    "poster_url": poster_url,
                },
            )
            connection.commit()
            print(f"Movie '{title}' added successfully.")
        except Exception as e:
            print(f"Error adding movie: {e}")


def delete_movie(title):
    """Delete a movie from the database."""
    with engine.connect() as connection:
        try:
            result = connection.execute(
                text("DELETE FROM movies WHERE title = :title"), {"title": title}
            )
            connection.commit()
            if result.rowcount > 0:
                print(f"Movie '{title}' deleted successfully.")
            else:
                print(f"Movie '{title}' not found.")
        except Exception as e:
            print(f"Error deleting movie: {e}")


def update_movie(title, rating):
    """Update a movie's rating in the database."""
    with engine.connect() as connection:
        try:
            result = connection.execute(
                text("UPDATE movies SET rating = :rating WHERE title = :title"),
                {"title": title, "rating": rating},
            )
            connection.commit()
            if result.rowcount > 0:
                print(f"Movie '{title}' updated successfully.")
            else:
                print(f"Movie '{title}' not found.")
        except Exception as e:
            print(f"Error updating movie: {e}")
