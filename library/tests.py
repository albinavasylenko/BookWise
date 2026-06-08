from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase

from .models import Author, Book, FavoriteBook, Genre, UserBookRating
from .services import get_recommendations_for_user


class LibraryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="reader", password="pass12345")
        self.other_user = User.objects.create_user(username="other", password="pass12345")
        self.author = Author.objects.create(name="Автор")
        self.other_author = Author.objects.create(name="Інший автор")
        self.genre = Genre.objects.create(name="Фантастика")
        self.other_genre = Genre.objects.create(name="Детектив")

    def create_book(self, title, author=None, genres=None, year=2020):
        book = Book.objects.create(
            title=title,
            author=author or self.author,
            description="Короткий опис книги.",
            publication_year=year,
        )
        book.genres.set(genres or [self.genre])
        return book

    def test_book_creation(self):
        book = self.create_book("Тестова книга")

        self.assertEqual(str(book), "Тестова книга")
        self.assertEqual(book.author, self.author)
        self.assertEqual(book.genres.count(), 1)

    def test_average_rating(self):
        book = self.create_book("Книга з рейтингом")
        UserBookRating.objects.create(user=self.user, book=book, rating=4)
        UserBookRating.objects.create(user=self.other_user, book=book, rating=5)

        self.assertEqual(book.average_rating(), 4.5)

    def test_unique_user_rating(self):
        book = self.create_book("Унікальна оцінка")
        UserBookRating.objects.create(user=self.user, book=book, rating=4)

        with self.assertRaises(IntegrityError):
            UserBookRating.objects.create(user=self.user, book=book, rating=5)

    def test_recommendation_service(self):
        liked = self.create_book("Улюблена книга", author=self.author, genres=[self.genre])
        recommended = self.create_book("Схожа книга", author=self.author, genres=[self.genre], year=2022)
        ignored = self.create_book("Інший жанр", author=self.other_author, genres=[self.other_genre])

        UserBookRating.objects.create(user=self.user, book=liked, rating=5)
        UserBookRating.objects.create(user=self.other_user, book=recommended, rating=5)
        FavoriteBook.objects.create(user=self.other_user, book=recommended)

        recommendations, show_popular = get_recommendations_for_user(self.user)

        self.assertFalse(show_popular)
        self.assertEqual(recommendations[0].book, recommended)
        self.assertNotIn(ignored, [item.book for item in recommendations])
