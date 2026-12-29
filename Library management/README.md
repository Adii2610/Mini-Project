# Library Management System

A modular Python-based Library Management System built using Object-Oriented Programming (OOP) principles and JSON-based data persistence.

## Features

- Add, update, delete, and search books.
- Register library members.
- Issue and return books.
- Prevent duplicate book issuing.
- Enforce member-specific borrowing limits.
- Calculate overdue fines.
- Maintain borrowing history.
- Support regular, student, and premium memberships.
- Save and restore library data using JSON.
- Handle invalid operations using custom exceptions.
- Verify core functionality through automated tests.

## Technologies Used

- Python 3
- Object-Oriented Programming
- JSON
- Python Standard Library

## Concepts Implemented

- Classes and objects
- Encapsulation
- Inheritance
- Polymorphism
- Composition
- Delegation
- Exception handling
- Serialization and deserialization
- Modular architecture
- Separation of concerns
- Automated testing

## Project Structure

```text
Library Management/
├── main.py
├── book.py
├── member.py
├── library.py
├── storage.py
├── exceptions.py
├── test_library.py
├── class_diagram.png
├── .gitignore
└── README.md
```

## Membership Rules

| Member Type | Borrowing Limit |
|---|---:|
| Regular Member | 2 books |
| Student Member | 3 books |
| Premium Member | 5 books |

- Borrowing period: 14 days.
- Overdue fine: ₹5 per day.

## Class Diagram

![Class Diagram](class_diagram.png)

## Installation

Python 3 is required. No external dependencies are needed.

## Running Tests

```bash
python test_library.py
```

The automated test suite covers:

1. Duplicate book issuing prevention.
2. Borrowing limit validation.
3. Invalid return validation.
4. Different membership rules.
5. JSON data persistence.
6. Book and Member class functionality.

## Data Persistence

Library records are stored in `library_data.json`. The storage module handles serialization, deserialization, object reconstruction, and file-related exceptions.

## Learning Objectives

This project was developed to gain practical experience in Python OOP, business logic implementation, modular software architecture, data persistence, and automated testing.

## Author

Aditya Yennam