from book import Book
from member import StudentMember
from library import Library


def main():
    library = Library()

    library.add_book(Book(1, "Atomic Habits", "James Clear"))

    library.register_member(
        StudentMember(1, "Aditya", "student@example.com")
    )

    library.issue_book(1, 1)

    print("Book issued successfully.")

    library.save_data("demo_library.json")


if __name__ == "__main__":
    main()