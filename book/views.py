from django.shortcuts import render
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from book.serializer import BookSerializer
from book.models import Book
from django.core.paginator import Paginator, EmptyPage

from django.db.models import Q
from rest_framework.permissions import IsAuthenticated


from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.authtoken.models import Token


class BookView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request):
        bookId = request.query_params.get('id')
        if not bookId:
            books = Book.objects.all()
            book_serializer = BookSerializer(books,many=True)
            return Response(book_serializer.data,status=status.HTTP_200_OK)
        book = get_object_or_404(Book,id=bookId)
        if book:
            book_serializer = BookSerializer(book)
            return Response(book_serializer.data,status=status.HTTP_200_OK)
        return Response({'message':'book not found'},status=status.HTTP_404_NOT_FOUND)

    def post(self,request):
        title = request.data.get('title')
        description = request.data.get('description')
        author = request.data.get('author')
        if not title or not description or not author:
            return Response(
                {"error": "title, description, and author are required"},
                status=status.HTTP_400_BAD_REQUEST
                    )           
        book_serializer = BookSerializer(data={'title':title,'description':description,'author':author})
        if book_serializer.is_valid():
            book_serializer.save()
            return Response(
                            {"message": "the book has been created"},
                            status=status.HTTP_200_OK
                                ) 
    def put(self,request):
        bookId = request.data.get('id')
        if not bookId:
            return Response({'error':'id is required'},status=status.HTTP_400_BAD_REQUEST)
        book = get_object_or_404(Book,id=bookId)
        title = request.data.get('title')
        author = request.data.get('author')
        description = request.data.get('description')
        if not title or not author or not description:
            return Response({'error':'title,author, and description are required'},status=status.HTTP_400_BAD_REQUEST)
        book.title = title
        book.author = author
        book.description = description
        book.save()
        return Response({'id':book.id,'author':book.author,'title':book.title,'description':book.description},status=status.HTTP_200_OK)
    def delete(self,request):
        bookId = request.data.get('id')
        if not bookId:
            return Response({'error':'id is required'},status=status.HTTP_400_BAD_REQUEST)
        book = get_object_or_404(Book,id=bookId)
        if book:
            book.delete()
            return Response({'message':'the book is deleted'},status=status.HTTP_200_OK)
        return Response({'error':'the book was not found'},status=status.HTTP_404_NOT_FOUND)





class SearchBookByAuthor(APIView):
    def get(self,request):
        books = Book.objects.all().order_by('id')

        author = request.query_params.get('author')

        if author:
            books = books.filter(author__icontains=author)

        page = request.query_params.get('page', 1)
        limit = request.query_params.get('limit', 10)

        try:
            page = int(page)
            limit = int(limit)

            if page < 1 or limit < 1:
                raise ValueError

        except (ValueError, TypeError):
            return Response(
                {"error": "page and limit must be positive integers"},
                status=status.HTTP_400_BAD_REQUEST
            )

        paginator = Paginator(books, limit)

        try:
            page_obj = paginator.page(page)
        except EmptyPage:
            return Response(
                {"error": "Page not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        results = [
            {
                "id": book.id,
                "title": book.title,
                "description": book.description,
                "author": book.author
            }
            for book in page_obj
        ]

        return Response({
            "count": paginator.count,
            "page": page,
            "limit": limit,
            "total_pages": paginator.num_pages,
            "results": results
        })



class CustomAuthToken(ObtainAuthToken):

    def post(self, request):
        serializer = self.serializer_class(
            data=request.data,
            context={'request': request}
        )

        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']
        token, created = Token.objects.get_or_create(user=user)

        return Response({
            'token': token.key,
            'user_id': user.id,
            'username': user.username
        })



class PingView(APIView):
    def get(self,request):
        return Response({'Pong'},status=status.HTTP_200_OK)


class EchoView(APIView):
    def post(self, request):
        return Response(request.data, status=200)