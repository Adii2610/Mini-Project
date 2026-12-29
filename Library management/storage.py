import json
from datetime import date

from book import Book
from member import Member, PremiumMember, StudentMember

class LibraryStorage:
    def __init__(self, library):
        self.library = library

    def serialize_loans(self):
        loans = {}

        for book_id, loan in self.library.loans.items():
            copied_loan = loan.copy()

            copied_loan["issue_date"] = copied_loan["issue_date"].isoformat()
            copied_loan["due_date"] = copied_loan["due_date"].isoformat()

            loans[book_id] = copied_loan

        return loans

    def save_data(self, filename="library_data.json"):
        try:
            books = []
            members = []

            for book in self.library.books.values():
                books.append(book.to_dict())

            for member in self.library.members.values():
                members.append(member.to_dict())

            data = {
                "books": books,
                "members": members,
                "loans": self.serialize_loans()
            }

            with open(filename, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)

            print("Library data saved successfully.")
            return True

        except PermissionError:
            print("Permission denied while saving data.")
            return False

        except OSError as error:
            print(f"File error: {error}")
            return False

        except (TypeError, ValueError, AttributeError) as error:
            print(f"Serialization error: {error}")
            return False

    def load_data(self, filename="library_data.json"):
        try:
            with open(filename, "r", encoding="utf-8") as file:
                data = json.load(file)

            books = {}
            members = {}
            loans = {}

            # Restore books
            for book_data in data["books"]:
                book = Book(
                    book_data["book_id"],
                    book_data["title"],
                    book_data["author"]
                )

                book.availability = book_data["availability"]

                books[book.book_id] = book

            # Restore members
            for member_data in data["members"]:

                member_type = member_data["member_type"]

                if member_type == "StudentMember":
                    member_class = StudentMember

                elif member_type == "PremiumMember":
                    member_class = PremiumMember

                elif member_type == "Member":
                    member_class = Member

                else:
                    raise ValueError(
                        f"Invalid member type: {member_type}"
                    )

                member = member_class(
                    member_data["member_id"],
                    member_data["name"],
                    member_data["email"]
                )

                member.borrowed_books = member_data["borrowed_books"]
                member.borrowed_limit = member_data["borrowed_limit"]

                # Restore borrowing history
                for record in member_data["borrowing_history"]:
                    copied_record = record.copy()

                    copied_record["issue_date"] = date.fromisoformat(
                        copied_record["issue_date"]
                    )

                    copied_record["due_date"] = date.fromisoformat(
                        copied_record["due_date"]
                    )

                    copied_record["return_date"] = date.fromisoformat(
                        copied_record["return_date"]
                    )

                    member.borrowing_history.append(copied_record)

                members[member.member_id] = member

            # Restore active loans
            for book_id, loan in data["loans"].items():

                loan["issue_date"] = date.fromisoformat(
                    loan["issue_date"]
                )

                loan["due_date"] = date.fromisoformat(
                    loan["due_date"]
                )

                loans[int(book_id)] = loan

            # Update library after successful reconstruction
            self.library.books = books
            self.library.members = members
            self.library.loans = loans

            print("Library data loaded successfully.")
            return True

        except FileNotFoundError:
            print("No saved library data found.")
            return False

        except PermissionError:
            print("Permission denied while loading data.")
            return False

        except json.JSONDecodeError:
            print("Invalid or corrupted JSON file.")
            return False

        except OSError as error:
            print(f"File error: {error}")
            return False

        except (KeyError, TypeError, ValueError, AttributeError) as error:
            print(f"Invalid library data: {error}")
            return False