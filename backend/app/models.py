from __future__ import annotations
from datetime import datetime
from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base
from .enums import Grade, QuestionType, Role


# ---------------------------------------------------------------
# Пользователи
# ---------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    login: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    age: Mapped[int] = mapped_column(Integer, nullable=False)

    grade: Mapped[Grade] = mapped_column(
        SAEnum(Grade, name="grade_enum", native_enum=True),
        nullable=False,
    )

    role: Mapped[Role] = mapped_column(
        SAEnum(Role, name="role_enum", native_enum=True),
        default=Role.USER,
        nullable=False,
    )
    onboarding_completed: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    progress: Mapped[list["Progress"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


# ---------------------------------------------------------------
# Карты (ступени)
# ---------------------------------------------------------------
class Map(Base):
    __tablename__ = "maps"

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")

    image: Mapped[str] = mapped_column(String(255), nullable=False)

    grade: Mapped[Grade] = mapped_column(
        SAEnum(Grade, name="grade_enum", native_enum=True),
        nullable=False,
        unique=True,
    )

    order_index: Mapped[int] = mapped_column(Integer, nullable=False)

    quests: Mapped[list["Quest"]] = relationship(
        back_populates="map", cascade="all, delete-orphan", order_by="Quest.order_index"
    )


# ---------------------------------------------------------------
# Квесты (точки на карте)
# ---------------------------------------------------------------
class Quest(Base):
    __tablename__ = "quests"

    id: Mapped[int] = mapped_column(primary_key=True)

    map_id: Mapped[int] = mapped_column(ForeignKey("maps.id", ondelete="CASCADE"))
    map: Mapped[Map] = relationship(back_populates="quests")

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")

    x: Mapped[float] = mapped_column(nullable=False)
    y: Mapped[float] = mapped_column(nullable=False)

    order_index: Mapped[int] = mapped_column(Integer, nullable=False)

    questions: Mapped[list["Question"]] = relationship(
        back_populates="quest",
        cascade="all, delete-orphan",
        order_by="Question.order_index",
    )


# ---------------------------------------------------------------
# Вопросы
# ---------------------------------------------------------------
class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True)

    quest_id: Mapped[int] = mapped_column(ForeignKey("quests.id", ondelete="CASCADE"))
    quest: Mapped[Quest] = relationship(back_populates="questions")

    text: Mapped[str] = mapped_column(Text, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, default="")

    type: Mapped[QuestionType] = mapped_column(
        SAEnum(QuestionType, name="question_type_enum", native_enum=True),
        nullable=False,
    )

    correct_value: Mapped[str | None] = mapped_column(String(255), nullable=True)

    correct_order: Mapped[str | None] = mapped_column(String(255), nullable=True)

    order_index: Mapped[int] = mapped_column(Integer, nullable=False)

    options: Mapped[list["AnswerOption"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="AnswerOption.order_index",
    )


# ---------------------------------------------------------------
# Варианты ответов
# ---------------------------------------------------------------
class AnswerOption(Base):
    __tablename__ = "answer_options"

    id: Mapped[int] = mapped_column(primary_key=True)

    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE")
    )
    question: Mapped[Question] = relationship(back_populates="options")

    text: Mapped[str] = mapped_column(Text, nullable=False)

    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    match_side: Mapped[str | None] = mapped_column(String(16), nullable=True)

    category: Mapped[str | None] = mapped_column(String(64), nullable=True)

    order_index: Mapped[int] = mapped_column(Integer, nullable=False)


# ---------------------------------------------------------------
# Прогресс
# ---------------------------------------------------------------
class Progress(Base):
    __tablename__ = "progress"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    user: Mapped[User] = relationship(back_populates="progress")

    quest_id: Mapped[int] = mapped_column(ForeignKey("quests.id", ondelete="CASCADE"))
    question_id: Mapped[int | None] = mapped_column(
        ForeignKey("questions.id", ondelete="SET NULL"), nullable=True
    )

    answer: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_correct: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        UniqueConstraint("user_id", "question_id", name="uq_progress_user_question"),
    )