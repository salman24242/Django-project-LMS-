from rest_framework import serializers
from .models import Book, Member, Borrow


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'isbn', 'copies_available']


class MemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Member
        fields = ['id', 'name', 'email', 'membership_date']
        read_only_fields = ['membership_date']


class BorrowSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)
    member_name = serializers.CharField(source='member.name', read_only=True)

    class Meta:
        model = Borrow
        fields = ['id', 'book', 'member', 'book_title', 'member_name', 'borrow_date', 'return_date']
        read_only_fields = ['borrow_date', 'return_date']


class BorrowCreateSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()
    member_id = serializers.IntegerField()