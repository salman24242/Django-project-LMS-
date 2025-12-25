import json
from django.http import JsonResponse, HttpResponseNotAllowed
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import Book, Member, Borrow

@csrf_exempt
def book_list_create(request):
    if request.method == "GET":
        books = Book.objects.all()
        data = [
            {
                "id": book.id,
                "title": book.title,
                "author": book.author,
                "isbn": book.isbn,
                "copies_available": book.copies_available,
            }
            for book in books
        ]
        return JsonResponse(data, safe=False)

    elif request.method == "POST":
        body = json.loads(request.body)
        book = Book.objects.create(
            title=body["title"],
            author=body["author"],
            isbn=body["isbn"],
            copies_available=body.get("copies_available", 1),
        )
        return JsonResponse({"message": "Book created", "id": book.id}, status=201)

    return HttpResponseNotAllowed(["GET", "POST"])


@csrf_exempt
def book_detail(request, book_id):
    try:
        book = Book.objects.get(id=book_id)
    except Book.DoesNotExist:
        return JsonResponse({"error": "Book not found"}, status=404)

    if request.method == "GET":
        return JsonResponse({
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "isbn": book.isbn,
            "copies_available": book.copies_available,
        })

    elif request.method == "PUT":
        body = json.loads(request.body)
        book.title = body.get("title", book.title)
        book.author = body.get("author", book.author)
        book.isbn = body.get("isbn", book.isbn)
        book.copies_available = body.get("copies_available", book.copies_available)
        book.save()
        return JsonResponse({"message": "Book updated"})

    elif request.method == "DELETE":
        book.delete()
        return JsonResponse({"message": "Book deleted"})

    return HttpResponseNotAllowed(["GET", "PUT", "DELETE"])


@csrf_exempt
def member_list_create(request):
    if request.method == "GET":
        members = Member.objects.all()
        data = [
            {
                "id": m.id,
                "name": m.name,
                "email": m.email,
                "membership_date": m.membership_date,
            }
            for m in members
        ]
        return JsonResponse(data, safe=False)

    elif request.method == "POST":
        body = json.loads(request.body)
        member = Member.objects.create(
            name=body["name"],
            email=body["email"],
        )
        return JsonResponse({"message": "Member created", "id": member.id}, status=201)

    return HttpResponseNotAllowed(["GET", "POST"])


@csrf_exempt
def member_detail(request, member_id):
    try:
        member = Member.objects.get(id=member_id)
    except Member.DoesNotExist:
        return JsonResponse({"error": "Member not found"}, status=404)

    if request.method == "GET":
        return JsonResponse({
            "id": member.id,
            "name": member.name,
            "email": member.email,
            "membership_date": member.membership_date,
        })

    elif request.method == "PUT":
        body = json.loads(request.body)
        member.name = body.get("name", member.name)
        member.email = body.get("email", member.email)
        member.save()
        return JsonResponse({"message": "Member updated"})

    elif request.method == "DELETE":
        member.delete()
        return JsonResponse({"message": "Member deleted"})

    return HttpResponseNotAllowed(["GET", "PUT", "DELETE"])


@csrf_exempt
def borrow_list_create(request):
    if request.method == "GET":
        borrows = Borrow.objects.all()
        data = [
            {
                "id": b.id,
                "book": b.book.title,
                "member": b.member.name,
                "borrow_date": b.borrow_date,
                "return_date": b.return_date,
            }
            for b in borrows
        ]
        return JsonResponse(data, safe=False)

    elif request.method == "POST":
        body = json.loads(request.body)

        try:
            book = Book.objects.get(id=body["book_id"])
            member = Member.objects.get(id=body["member_id"])
        except (Book.DoesNotExist, Member.DoesNotExist):
            return JsonResponse({"error": "Book or Member not found"}, status=404)

        if book.copies_available <= 0:
            return JsonResponse({"error": "No copies available"}, status=400)

        Borrow.objects.create(
            book=book,
            member=member,
            borrow_date=timezone.now(),
        )
        book.copies_available -= 1
        book.save()

        return JsonResponse({"message": "Book borrowed"}, status=201)

    return HttpResponseNotAllowed(["GET", "POST"])


@csrf_exempt
def return_book(request, borrow_id):
    try:
        borrow = Borrow.objects.get(id=borrow_id)
    except Borrow.DoesNotExist:
        return JsonResponse({"error": "Borrow record not found"}, status=404)

    if request.method == "POST":
        if borrow.return_date is not None:
            return JsonResponse({"error": "Book already returned"}, status=400)

        borrow.return_date = timezone.now()
        borrow.save()

        book = borrow.book
        book.copies_available += 1
        book.save()

        return JsonResponse({"message": "Book returned"})

    return HttpResponseNotAllowed(["POST"])
