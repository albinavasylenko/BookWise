from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RatingForm, RegistrationForm
from .models import Book, FavoriteBook, Genre, ReadBook, UserBookRating
from .services import get_popular_books, get_recommendations_for_user, toggle_favorite


def home(request):
    return render(request, "home.html")


def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Реєстрацію завершено. Вітаємо у BookWise!")
            return redirect("home")
    else:
        form = RegistrationForm()
    return render(request, "registration/register.html", {"form": form})


def book_list(request):
    books = Book.objects.select_related("author").prefetch_related("genres").annotate(avg_rating=Avg("ratings__rating"))
    genres = Genre.objects.all()

    query = request.GET.get("q", "").strip()
    genre_id = request.GET.get("genre", "").strip()
    sort = request.GET.get("sort", "").strip()

    if query:
        books = books.filter(Q(title__icontains=query) | Q(author__name__icontains=query))

    if genre_id:
        books = books.filter(genres__id=genre_id)

    if sort == "rating":
        books = books.order_by("-avg_rating", "title")
    elif sort == "year":
        books = books.order_by("-publication_year", "title")
    else:
        books = books.order_by("title")

    context = {
        "books": books.distinct(),
        "genres": genres,
        "selected_genre": genre_id,
        "query": query,
        "sort": sort,
    }
    return render(request, "library/book_list.html", context)


def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related("author").prefetch_related("genres"), pk=pk)
    user_rating = None
    is_favorite = False
    is_read = False

    if request.user.is_authenticated:
        user_rating = UserBookRating.objects.filter(user=request.user, book=book).first()
        is_favorite = FavoriteBook.objects.filter(user=request.user, book=book).exists()
        is_read = ReadBook.objects.filter(user=request.user, book=book).exists()

    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.info(request, "Увійдіть, щоб зберігати оцінки та вподобання.")
            return redirect("login")

        action = request.POST.get("action")
        if action == "rate":
            form = RatingForm(request.POST, instance=user_rating)
            if form.is_valid():
                rating = form.save(commit=False)
                rating.user = request.user
                rating.book = book
                rating.save()
                messages.success(request, "Оцінку збережено.")
                return redirect("book_detail", pk=book.pk)
        elif action == "favorite":
            added = toggle_favorite(request.user, book)
            messages.success(request, "Книгу додано в обране." if added else "Книгу прибрано з обраного.")
            return redirect("book_detail", pk=book.pk)
        elif action == "read":
            ReadBook.objects.get_or_create(user=request.user, book=book)
            messages.success(request, "Книгу позначено як прочитану.")
            return redirect("book_detail", pk=book.pk)
    else:
        form = RatingForm(instance=user_rating)

    context = {
        "book": book,
        "form": form,
        "user_rating": user_rating,
        "is_favorite": is_favorite,
        "is_read": is_read,
    }
    return render(request, "library/book_detail.html", context)


@login_required
def recommendations(request):
    recommendations_list, show_popular = get_recommendations_for_user(request.user)
    popular_books = get_popular_books() if show_popular else []
    return render(
        request,
        "library/recommendations.html",
        {
            "recommendations": recommendations_list,
            "show_popular": show_popular,
            "popular_books": popular_books,
        },
    )


@login_required
def profile(request):
    ratings = (
        UserBookRating.objects.filter(user=request.user)
        .select_related("book__author")
        .prefetch_related("book__genres")
    )
    favorites = FavoriteBook.objects.filter(user=request.user).select_related("book__author").prefetch_related("book__genres")
    read_books = ReadBook.objects.filter(user=request.user).select_related("book__author").prefetch_related("book__genres")
    return render(
        request,
        "library/profile.html",
        {
            "ratings": ratings,
            "favorites": favorites,
            "read_books": read_books,
        },
    )
