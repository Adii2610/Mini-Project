class Member:
    def __init__(self, member_id, name, email):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.borrowed_books = []
        self.borrowed_limit = 2
        self.borrowing_history = []

    def to_dict(self):
        history = []

        for record in self.borrowing_history:
            copied_record = record.copy()

            copied_record["issue_date"] = copied_record["issue_date"].isoformat()
            copied_record["due_date"] = copied_record["due_date"].isoformat()
            copied_record["return_date"] = copied_record["return_date"].isoformat()

            history.append(copied_record)            

        return {
            "member_id": self.member_id,
            "name": self.name,
            "email": self.email,
            "borrowed_books": self.borrowed_books,
            "borrowed_limit": self.borrowed_limit,
            "borrowing_history": history,
            "member_type": type(self).__name__
        }

class StudentMember(Member):
    def __init__(self, member_id, name, email):
        super().__init__(member_id, name, email)
        self.borrowed_limit = 3

class PremiumMember(Member):
    def __init__(self, member_id, name, email):
        super().__init__(member_id, name, email)
        self.borrowed_limit = 5
