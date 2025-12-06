import movie_storage_sql as storage
from movies import command_add_movie


def setup_function():
    """Clear movies before each test to ensure reproducibility."""
    # Drop all movies to start fresh
    for name in list(storage.list_movies().keys()):
        storage.delete_movie(name)


def test_add_and_list_movie():
    """Test adding and listing a movie directly via storage."""
    storage.add_movie("Inception", 2010, 8.8)
    movies = storage.list_movies()
    assert "Inception" in movies
    assert movies["Inception"]["year"] == 2010
    assert movies["Inception"]["rating"] == 8.8


def test_update_movie_rating():
    """Test updating a movie rating."""
    storage.add_movie("Inception", 2010, 8.8)
    storage.update_movie("Inception", 9.0)
    movies = storage.list_movies()
    assert movies["Inception"]["rating"] == 9.0


def test_delete_movie():
    """Test deleting a movie."""
    storage.add_movie("Inception", 2010, 8.8)
    storage.delete_movie("Inception")
    movies = storage.list_movies()
    assert "Inception" not in movies


def test_add_movie_via_command(monkeypatch):
    """Test adding a movie via OMDb API integration."""
    monkeypatch.setattr("builtins.input", lambda _: "Titanic")
    command_add_movie()
    movies = storage.list_movies()
    assert "Titanic" in movies
    assert movies["Titanic"]["poster_url"].startswith("https://img.omdbapi.com/")
