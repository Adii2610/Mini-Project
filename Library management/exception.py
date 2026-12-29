class BookNotFoundError(Exception):
    pass

class MemberNotFoundError(Exception):
    pass

class BookUnavailableError(Exception):
    pass

class BorrowingLimitExceededError(Exception):
    pass

class InvalidReturnError(Exception):
    pass

class DuplicateBookError(Exception):
    pass

class DuplicateMemberError(Exception):
    pass