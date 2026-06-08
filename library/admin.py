from django.contrib import admin

from .models import Author, Book, FavoriteBook, Genre, ReadBook, UserBookRating


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name", "bio")


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "publication_year", "average_rating")
    search_fields = ("title", "author__name", "description")
    list_filter = ("genres", "publication_year")
    filter_horizontal = ("genres",)


@admin.register(UserBookRating)
class UserBookRatingAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "rating", "updated_at")
    search_fields = ("user__username", "book__title")
    list_filter = ("rating", "created_at")


@admin.register(FavoriteBook)
class FavoriteBookAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "created_at")
    search_fields = ("user__username", "book__title")
    list_filter = ("created_at",)


@admin.register(ReadBook)
class ReadBookAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "created_at")
    search_fields = ("user__username", "book__title")
    list_filter = ("created_at",)
