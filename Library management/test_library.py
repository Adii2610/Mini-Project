import tempfile
from pathlib import Path
from datetime import date

from book import Book
from member import PremiumMember, StudentMember, Member
from library import Library

from exception import(
    BookUnavailableError,
    BorrowingLimitExceededError,
    InvalidReturnError
)

# ==========================================
# TEST 1: Prevent duplicate book issuing
# ==========================================

def test_duplicate_issuing():
    library = Library()

    library.add_book(Book(101, "Ikigai", "Hector Garcia"))

    library.register_member(Member(201, "Aditya", "a@example.com"))
    library.register_member(Member(202, "Rahul", "r@example.com"))

    library.issue_book(101, 201)

    try:
        library.issue_book(101, 202)

    except BookUnavailableError:
        assert library.books[101].availability is False
        assert library.members[201].borrowed_books == [101]
        assert library.members[202].borrowed_books == []
        assert len(library.loans) == 1
        return

    raise AssertionError("Same book issued to two members.")


# ==========================================
# TEST 2: Borrowing limit
# ==========================================

def test_borrowing_limit():
    library = Library()

    member = Member(201, "Aditya", "a@example.com")
    library.register_member(member)

    for i in range(1, 4):
        library.add_book(Book(i, f"Book {i}", "Author"))

    library.issue_book(1, 201)
    library.issue_book(2, 201)

    try:
        library.issue_book(3, 201)

    except BorrowingLimitExceededError:
        assert len(member.borrowed_books) == 2
        assert library.books[3].availability is True
        assert 3 not in library.loans
        return

    raise AssertionError("Borrowing limit exceeded.")


# ==========================================
# TEST 3: Invalid return
# ==========================================

def test_invalid_return():
    library = Library()

    library.add_book(Book(101, "Ikigai", "Hector Garcia"))

    library.register_member(Member(201, "Aditya", "a@example.com"))
    library.register_member(Member(202, "Rahul", "r@example.com"))

    # Return a book that was never issued
    try:
        library.return_book(101, 201)

    except InvalidReturnError:
        pass

    else:
        raise AssertionError("Unissued book return accepted.")

    library.issue_book(101, 201)

    # Return another member's book
    try:
        library.return_book(101, 202)

    except InvalidReturnError:
        pass

    else:
        raise AssertionError("Another member's return accepted.")

    assert library.books[101].availability is False
    assert library.members[201].borrowed_books == [101]
    assert library.members[202].borrowed_books == []
    assert library.loans[101]["member_id"] == 201

    # Valid return
    assert library.return_book(101, 201) is True
    assert library.books[101].availability is True
    assert 101 not in library.loans


# ==========================================
# TEST 4: Different member type rules
# ==========================================

def test_member_types():

    member_types = [
        (Member, 2),
        (StudentMember, 3),
        (PremiumMember, 5)
    ]

    for member_class, expected_limit in member_types:

        library = Library()

        member = member_class(
            201, "Test Member", "test@example.com"
        )

        library.register_member(member)

        assert member.borrowed_limit == expected_limit

        for i in range(1, expected_limit + 2):
            library.add_book(
                Book(i, f"Book {i}", "Author")
            )

        for i in range(1, expected_limit + 1):
            library.issue_book(i, 201)

        try:
            library.issue_book(expected_limit + 1, 201)

        except BorrowingLimitExceededError:
            pass

        else:
            raise AssertionError(
                f"{member_class.__name__} limit failed."
            )

        assert len(member.borrowed_books) == expected_limit
        assert len(library.loans) == expected_limit

        assert library.books[
            expected_limit + 1
        ].availability is True


# ==========================================
# TEST 5: JSON data persistence
# ==========================================

def test_data_persistence():

    with tempfile.TemporaryDirectory() as temp_dir:

        filename = str(
            Path(temp_dir) / "test_library.json"
        )

        library = Library()

        library.add_book(
            Book(101, "Ikigai", "Hector Garcia")
        )

        library.add_book(
            Book(102, "Atomic Habits", "James Clear")
        )

        library.register_member(
            StudentMember(201, "Aditya", "a@example.com")
        )

        # Create borrowing history
        library.issue_book(101, 201)
        library.return_book(101, 201)

        # Create active loan
        library.issue_book(102, 201)

        # Save records
        assert library.save_data(filename) is True

        assert Path(filename).exists()

        # Create a fresh library instance
        new_library = Library()

        assert new_library.load_data(filename) is True

        # Verify books
        assert len(new_library.books) == 2
        assert new_library.books[101].title == "Ikigai"
        assert new_library.books[101].availability is True
        assert new_library.books[102].availability is False

        # Verify member
        member = new_library.members[201]

        assert member.name == "Aditya"
        assert isinstance(member, StudentMember)
        assert member.borrowed_limit == 3
        assert member.borrowed_books == [102]

        # Verify borrowing history
        assert len(member.borrowing_history) == 1
        assert member.borrowing_history[0]["book_id"] == 101

        assert isinstance(
            member.borrowing_history[0]["return_date"],
            date
        )

        # Verify active loans
        assert 102 in new_library.loans
        assert new_library.loans[102]["member_id"] == 201

        assert isinstance(
            new_library.loans[102]["due_date"],
            date
        )

        # Verify restored objects are functional
        assert new_library.return_book(102, 201) is True
        assert new_library.books[102].availability is True


# ==========================================
# TEST 6: Book and Member class functionality
# ==========================================

def test_class_functionality():

    book = Book(101, "Ikigai", "Hector Garcia")

    assert book.book_id == 101
    assert book.title == "Ikigai"
    assert book.author == "Hector Garcia"
    assert book.availability is True

    member1 = Member(201, "Aditya", "a@example.com")
    member2 = Member(202, "Rahul", "r@example.com")

    assert member1.member_id == 201
    assert member1.name == "Aditya"
    assert member1.email == "a@example.com"
    assert member1.borrowed_limit == 2
    assert member1.borrowed_books == []
    assert member1.borrowing_history == []

    # Verify independent object state
    member1.borrowed_books.append(101)

    assert member1.borrowed_books == [101]
    assert member2.borrowed_books == []

    # Verify serialization
    assert book.to_dict()["book_id"] == 101
    assert member1.to_dict()["member_id"] == 201


# ==========================================
# RUN ALL TESTS
# ==========================================

def run_all_tests():

    tests = [
        ("Prevent duplicate book issuing", test_duplicate_issuing),
        ("Borrowing limit validation", test_borrowing_limit),
        ("Invalid return validation", test_invalid_return),
        ("Different member type rules", test_member_types),
        ("JSON data persistence", test_data_persistence),
        ("Book and Member functionality", test_class_functionality)
    ]

    passed = 0
    failed = 0

    print("\n" + "=" * 60)
    print("LIBRARY MANAGEMENT SYSTEM - TEST REPORT")
    print("=" * 60)

    for index, (name, test_function) in enumerate(tests, 1):

        try:
            test_function()

            print(f"[PASS] Test {index}: {name}")
            passed += 1

        except Exception as error:

            print(f"[FAIL] Test {index}: {name}")
            print(f"       Error: {type(error).__name__}: {error}")

            failed += 1

    print("\n" + "=" * 60)
    print("FINAL TEST SUMMARY")
    print("=" * 60)

    print(f"Total Tests : {len(tests)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print(f"Success Rate: {passed / len(tests) * 100:.2f}%")

    if failed == 0:
        print("STATUS      : ALL AUTOMATED TESTS PASSED")
    else:
        print("STATUS      : SOME TESTS FAILED")

    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()