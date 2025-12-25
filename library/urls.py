from django.urls import path
from . import views

urlpatterns = [
    # Book APIs
    path('api/books/', views.book_list_create),
    path('api/books/<int:book_id>/', views.book_detail),

    # Member APIs
    path('api/members/', views.member_list_create),
    path('api/members/<int:member_id>/', views.member_detail),

    # Borrow APIs
    path('api/borrows/', views.borrow_list_create),
    path('api/borrows/return/<int:borrow_id>/', views.return_book),
]
