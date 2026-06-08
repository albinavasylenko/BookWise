from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg


class Author(models.Model):
    name = models.CharField("ім'я", max_length=150)
    bio = models.TextField("біографія", blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "автор"
        verbose_name_plural = "автори"

    def __str__(self):
        return self.name


class Genre(models.Model):
    name = models.CharField("назва", max_length=80, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "жанр"
        verbose_name_plural = "жанри"

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField("назва", max_length=200)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="books", verbose_name="автор")
    genres = models.ManyToManyField(Genre, related_name="books", verbose_name="жанри")
    description = models.TextField("опис")
    publication_year = models.PositiveIntegerField("рік видання")
    cover_url = models.URLField("посилання на обкладинку", blank=True)
    created_at = models.DateTimeField("створено", auto_now_add=True)
    updated_at = models.DateTimeField("оновлено", auto_now=True)

    class Meta:
        ordering = ["title"]
        verbose_name = "книга"
        verbose_name_plural = "книги"

    def __str__(self):
        return self.title

    def average_rating(self):
        value = self.ratings.aggregate(avg=Avg("rating"))["avg"]
        return round(value, 1) if value else 0


class UserBookRating(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="book_ratings")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="ratings")
    rating = models.PositiveSmallIntegerField(
        "оцінка",
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    created_at = models.DateTimeField("створено", auto_now_add=True)
    updated_at = models.DateTimeField("оновлено", auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "book"], name="unique_user_book_rating"),
        ]
        ordering = ["-updated_at"]
        verbose_name = "оцінка книги"
        verbose_name_plural = "оцінки книг"

    def __str__(self):
        return f"{self.user} - {self.book}: {self.rating}"


class FavoriteBook(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorite_books")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="favorites")
    created_at = models.DateTimeField("створено", auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "book"], name="unique_user_favorite_book"),
        ]
        ordering = ["-created_at"]
        verbose_name = "обрана книга"
        verbose_name_plural = "обрані книги"

    def __str__(self):
        return f"{self.user} - {self.book}"


class ReadBook(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="read_books")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="reads")
    created_at = models.DateTimeField("створено", auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "book"], name="unique_user_read_book"),
        ]
        ordering = ["-created_at"]
        verbose_name = "прочитана книга"
        verbose_name_plural = "прочитані книги"

    def __str__(self):
        return f"{self.user} - {self.book}"
