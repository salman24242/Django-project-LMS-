from django.urls import path
from .views import (
    BookListCreateView,
    BookDetailView,
    MemberListCreateView,
    MemberDetailView,
    BorrowListCreateView,
    ReturnBookView,
)

urlpatterns = [
    # Books
    path('api/books/', BookListCreateView.as_view(), name='book-list-create'),
    path('api/books/<int:book_id>/', BookDetailView.as_view(), name='book-detail'),

    # Members
    path('api/members/', MemberListCreateView.as_view(), name='member-list-create'),
    path('api/members/<int:member_id>/', MemberDetailView.as_view(), name='member-detail'),

    # Borrows
    path('api/borrows/', BorrowListCreateView.as_view(), name='borrow-list-create'),
    path('api/borrows/<int:borrow_id>/return/', ReturnBookView.as_view(), name='return-book'),
]
