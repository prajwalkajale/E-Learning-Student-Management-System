"""
student.py — Encapsulation + Inheritance
"""

class Student:
    def __init__(self, student_id, name, email, age):
        self.__student_id = student_id   # private (encapsulation)
        self.__name       = name
        self.__email      = email
        self.__age        = age

    # Getters
    def get_id(self):    return self.__student_id
    def get_name(self):  return self.__name
    def get_email(self): return self.__email
    def get_age(self):   return self.__age

    # Setter with validation
    def set_email(self, email):
        if "@" not in email:
            raise ValueError("Invalid email.")
        self.__email = email

    def display(self):
        print(f"  ID    : {self.__student_id}")
        print(f"  Name  : {self.__name}")
        print(f"  Email : {self.__email}")
        print(f"  Age   : {self.__age}")

    @classmethod
    def from_db_row(cls, row):
        return cls(row["student_id"], row["name"], row["email"], row["age"])

    def __str__(self):
        return f"Student({self.__student_id}, {self.__name})"


class PremiumStudent(Student):
    """Inheritance — extends Student with a plan field."""

    def __init__(self, student_id, name, email, age, plan="monthly"):
        super().__init__(student_id, name, email, age)
        self.plan = plan

    def display(self):           # Polymorphism — overrides parent display()
        super().display()
        print(f"  Plan  : {self.plan}")
