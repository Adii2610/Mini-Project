import json 
from datetime import date, timedelta

from book import Book
from member import Member, PremiumMember, StudentMember
from storage import LibraryStorage

from exception import (
    BookNotFoundError,
    MemberNotFoundError,
    BookUnavailableError,
    BorrowingLimitExceededError,
    InvalidReturnError,
    DuplicateBookError,
    DuplicateMemberError
)

class Library:
    def __init__(self):
        self.books = {}
        self.members = {}
        self.loans = {}

        self.storage = LibraryStorage(self)

    def add_book(self, book):
        if book.book_id in self.books:
            raise DuplicateBookError(
                f"Book ID {book.book_id} already exists."
            )

        self.books[book.book_id] = book

    def register_member(self, member):
        if member.member_id in self.members:
            raise DuplicateMemberError(
                f"Member ID {member.member_id} already exists."
            )

        self.members[member.member_id] = member

    def search_by_id(self, book_id):
        if book_id not in self.books:
            raise BookNotFoundError(
                f"Book ID {book_id} not found."
            )

        return self.books[book_id]

    def search_by_title(self, title):
        result = []

        for book in self.books.values():
            if book.title.lower() == title.lower():
                result.append(book)

        return result

    def search_by_author(self, author):
        result = []

        for book in self.books.values():
            if book.author.lower() == author.lower():
                result.append(book)

        return result

    def update_book(self, book_id, title, author):
        book = self.search_by_id(book_id)

        book.title = title
        book.author = author

        return book

    def delete_book(self, book_id):
        book = self.search_by_id(book_id)

        if not book.availability:
            raise BookUnavailableError(
                "Cannot delete an issued book."
            )

        del self.books[book_id]

        return True

    def issue_book(self, book_id, member_id):
        book = self.search_by_id(book_id)
        member = self.members.get(member_id)

        if member is None:
            raise MemberNotFoundError(
                f"Member ID {member_id} not found."
            )

        if len(member.borrowed_books) >= member.borrowed_limit:
            raise BorrowingLimitExceededError(
                f"Member {member.name} has reached the borrowing limit."
            )

        if not book.availability:
            raise BookUnavailableError(
                f"Book '{book.title}' is currently unavailable."
            )

        book.availability = False
        member.borrowed_books.append(book_id)

        issue_date = date.today()
        due_date = issue_date + timedelta(days=14)

        self.loans[book_id] = {
            "member_id": member_id,
            "issue_date": issue_date,
            "due_date": due_date
        }

        return True

    def return_book(self, book_id, member_id):
        book = self.search_by_id(book_id)
        member = self.members.get(member_id)
        loan = self.loans.get(book_id)

        if member is None:
            raise MemberNotFoundError(
                f"Member ID {member_id} not found."
            )

        if loan is None:
            raise InvalidReturnError(
                "This book has not been issued."
            )

        if (
            book_id not in member.borrowed_books
            or loan["member_id"] != member_id
        ):
            raise InvalidReturnError(
                "This book was not issued to this member."
            )

        due_date = loan["due_date"]
        return_date = date.today()

        overdue_days = max(0, (return_date - due_date).days)
        fine = overdue_days * 5

        history_record = {
            "book_id": book_id,
            "issue_date": loan["issue_date"],
            "due_date": due_date,
            "return_date": return_date,
            "overdue_days": overdue_days,
            "fine": fine
        }

        member.borrowing_history.append(history_record)

        book.availability = True
        member.borrowed_books.remove(book_id)

        del self.loans[book_id]

        print(f"Fine: Rs. {fine}")

        return True
        
    def get_borrowing_history(self, member_id):
        member = self.members.get(member_id)

        if member is None:
            raise MemberNotFoundError(
                f"Member ID {member_id} not found."
            )

        return member.borrowing_history

    def save_data(self, filename="library_data.json"):
        return self.storage.save_data(filename)

    def load_data(self, filename="library_data.json"):
        return self.storage.load_data(filename)

