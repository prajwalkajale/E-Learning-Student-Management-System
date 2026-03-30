"""
course.py — Abstraction (ABC)
"""

from abc import ABC, abstractmethod

class Course(ABC):
    def __init__(self, course_id, title, duration):
        self.course_id = course_id
        self.title     = title
        self.duration  = duration

    @abstractmethod
    def get_type(self):   # must be implemented by subclasses
        pass

    @abstractmethod
    def get_fee(self):
        pass

    def display(self):
        print(f"  ID       : {self.course_id}")
        print(f"  Title    : {self.title}")
        print(f"  Duration : {self.duration} hrs")
        print(f"  Type     : {self.get_type()}")
        print(f"  Fee      : Rs.{self.get_fee()}")


class FreeCourse(Course):
    def get_type(self): return "Free"
    def get_fee(self):  return 0


class PaidCourse(Course):
    def __init__(self, course_id, title, duration, fee):
        super().__init__(course_id, title, duration)
        self.__fee = fee

    def get_type(self): return "Paid"
    def get_fee(self):  return self.__fee
