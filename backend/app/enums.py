from enum import Enum


class Grade(str, Enum):
    GRADE_8 = "8"
    GRADE_9 = "9"
    GRADE_10 = "10"
    GRADE_11 = "11"
    COURSE_1 = "1_course"
    COURSE_2 = "2_course"
    COURSE_3 = "3_course"
    COURSE_4 = "4_course"


class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"


class QuestionType(str, Enum):
    SINGLE = "single"
    MULTIPLE = "multiple"
    MATCHING = "matching"
    ORDERING = "ordering"
    DRAG_DROP = "drag_drop"
    NUMERIC = "numeric"