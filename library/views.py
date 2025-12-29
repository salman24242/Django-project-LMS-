from rest_framework import status
from rest_framework.views import APIView
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView
)
from rest_framework.response import Response
from django.utils import timezone
from django.shortcuts import get_object_or_404
from .models import Book, Member, Borrow
from .serializers import (
    BookSerializer,
    MemberSerializer,
    BorrowSerializer,
    BorrowCreateSerializer
)

class BookListCreateView(ListCreateAPIView):
    """
    GET: List all books
    POST: Create a new book

    Using Django REST Framework's generic views
    Automatically handles pagination, filtering, etc.
    """
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    def create(self, request, *args, **kwargs):
        """Override create to add custom response message"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        return Response(
            {
                "message": "Book created",
                "id": serializer.data['id']
            },
            status=status.HTTP_201_CREATED
        )


class BookDetailView(RetrieveUpdateDestroyAPIView):
    """
    GET: Retrieve a book
    PUT/PATCH: Update a book
    DELETE: Delete a book
    """
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    lookup_url_kwarg = 'book_id'

    def update(self, request, *args, **kwargs):
        """Override update to add custom response message"""
        partial = kwargs.pop('partial', True)  # Allow partial updates
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return Response({"message": "Book updated"})

    def destroy(self, request, *args, **kwargs):
        """Override destroy to add custom response message"""
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({"message": "Book deleted"})


class MemberListCreateView(ListCreateAPIView):
    """
    GET: List all members
    POST: Create a new member
    """
    queryset = Member.objects.all()
    serializer_class = MemberSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)

        return Response(
            {
                "message": "Member created",
                "id": serializer.data['id']
            },
            status=status.HTTP_201_CREATED
        )


class MemberDetailView(RetrieveUpdateDestroyAPIView):
    """
    GET: Retrieve a member
    PUT/PATCH: Update a member
    DELETE: Delete a member
    """
    queryset = Member.objects.all()
    serializer_class = MemberSerializer
    lookup_url_kwarg = 'member_id'

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', True)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return Response({"message": "Member updated"})

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response({"message": "Member deleted"})



class BorrowListCreateView(APIView):
    """
    GET: List all borrows
    POST: Create a new borrow (borrow a book)

    Using APIView for more custom logic
    """

    def get(self, request):
        """List all borrow records"""
        borrows = Borrow.objects.all()
        serializer = BorrowSerializer(borrows, many=True)
        return Response(serializer.data)

    def post(self, request):
        """Create a new borrow record"""
        serializer = BorrowCreateSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        book_id = serializer.validated_data['book_id']
        member_id = serializer.validated_data['member_id']

        # Get book and member objects
        book = get_object_or_404(Book, id=book_id)
        member = get_object_or_404(Member, id=member_id)

        # Check if book is available
        if book.copies_available <= 0:
            return Response(
                {"error": "No copies available"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create borrow record
        Borrow.objects.create(
            book=book,
            member=member,
            borrow_date=timezone.now()
        )

        # Update book availability
        book.copies_available -= 1
        book.save()

        return Response(
            {"message": "Book borrowed"},
            status=status.HTTP_201_CREATED
        )


class ReturnBookView(APIView):
    """
    POST: Return a borrowed book
    """

    def post(self, request, borrow_id):
        """Return a borrowed book"""
        # Get borrow record
        borrow = get_object_or_404(Borrow, id=borrow_id)

        # Check if already returned
        if borrow.return_date is not None:
            return Response(
                {"error": "Book already returned"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Mark as returned
        borrow.return_date = timezone.now()
        borrow.save()

        # Update book availability
        book = borrow.book
        book.copies_available += 1
        book.save()

        return Response({"message": "Book returned"})