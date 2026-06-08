from dataclasses import dataclass

from django.db.models import Count

from .models import Book, FavoriteBook, ReadBook, UserBookRating


@dataclass
class Recommendation:
    book: Book
    score: float
    reasons: list[str]


def get_popular_books(limit=8):
    return (
        Book.objects.annotate(favorite_count=Count("favorites"), rating_count=Count("ratings"))
        .prefetch_related("genres")
        .select_related("author")
        .order_by("-favorite_count", "-rating_count", "-publication_year")[:limit]
    )


def get_recommendations_for_user(user, limit=12):
    liked_ratings = (
        UserBookRating.objects.filter(user=user, rating__gte=4)
        .select_related("book__author")
        .prefetch_related("book__genres")
    )
    liked_books = [rating.book for rating in liked_ratings]

    if not liked_books:
        return [], True

    favorite_genre_ids = set()
    favorite_author_ids = set()
    for book in liked_books:
        favorite_author_ids.add(book.author_id)
        favorite_genre_ids.update(book.genres.values_list("id", flat=True))

    rated_book_ids = UserBookRating.objects.filter(user=user).values_list("book_id", flat=True)
    read_book_ids = ReadBook.objects.filter(user=user).values_list("book_id", flat=True)

    candidates = (
        Book.objects.exclude(id__in=rated_book_ids)
        .exclude(id__in=read_book_ids)
        .select_related("author")
        .prefetch_related("genres")
        .annotate(favorite_count=Count("favorites"))
    )

    recommendations = []
    for book in candidates:
        score = 0.0
        reasons = []
        book_genre_ids = set(book.genres.values_list("id", flat=True))

        if book_genre_ids & favorite_genre_ids:
            score += 3
            reasons.append("Рекомендовано через улюблений жанр")

        if book.author_id in favorite_author_ids:
            score += 2.5
            reasons.append("Схожий автор")

        avg_rating = book.average_rating()
        if avg_rating >= 4:
            score += 2
            reasons.append("Високий рейтинг")
        elif avg_rating >= 3:
            score += 1

        if book.favorite_count:
            score += min(book.favorite_count, 3) * 0.7
            reasons.append("Книгу часто додають в обране")

        if score > 0:
            recommendations.append(Recommendation(book=book, score=round(score, 2), reasons=reasons))

    recommendations.sort(key=lambda item: (item.score, item.book.average_rating(), item.book.publication_year), reverse=True)
    return recommendations[:limit], False


def toggle_favorite(user, book):
    favorite, created = FavoriteBook.objects.get_or_create(user=user, book=book)
    if not created:
        favorite.delete()
    return created
