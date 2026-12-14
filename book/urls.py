from django.urls import path
from book.views import BookView
urlpattern =[
    path('books',BookView.as_view()),
]