from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from .enums import Grade, QuestionType, Role


# ---------- Пользователь / Auth ----------
class UserRegister(BaseModel):
    login: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=6, max_length=128)
    age: int = Field(ge=8, le=30)
    grade: Grade


class UserLogin(BaseModel):
    login: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    login: str
    age: int
    grade: Grade
    role: Role
    onboarding_completed: bool
    created_at: datetime


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Карты / квесты / вопросы ----------
class AnswerOptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    text: str
    match_side: str | None = None
    category: str | None = None
    order_index: int
    # is_correct намеренно НЕ отдаём


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    text: str
    type: QuestionType
    order_index: int
    options: list[AnswerOptionOut]


class QuestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    theory_text: str = ""
    x: float
    y: float
    order_index: int
    questions: list[QuestionOut]


class MapShortOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    image: str
    grade: Grade
    order_index: int


class MapOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    image: str
    grade: Grade
    order_index: int
    quests: list[QuestOut]


# ---------- Прогресс ----------
class AnswerIn(BaseModel):
    question_id: int
    answer: Any  # формат зависит от типа вопроса


class AnswerResultOut(BaseModel):
    is_correct: bool
    explanation: str | None = None
    # можно вернуть правильные id для single/multiple, но не обязательно
    correct_option_ids: list[int] | None = None


class ProgressOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    quest_id: int
    question_id: int | None
    answer: str | None
    is_correct: bool
    attempts: int
    updated_at: datetime


class QuestCompleteOut(BaseModel):
    quest_id: int
    completed: bool
    correct_count: int
    total_questions: int