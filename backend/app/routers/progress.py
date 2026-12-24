import json
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_session
from ..deps import get_current_user
from ..enums import QuestionType
from ..models import AnswerOption, Progress, Question, Quest, User
from ..schemas import AnswerIn, AnswerResultOut, ProgressOut, QuestCompleteOut

router = APIRouter(prefix="/api/progress", tags=["progress"])


async def _check_answer(session: AsyncSession, question: Question, answer: Any) -> tuple[bool, list[int] | None]:
    options = (await session.execute(
        select(AnswerOption).where(AnswerOption.question_id == question.id)
    )).scalars().all()
    opts_by_id = {o.id: o for o in options}

    qtype = question.type

    if qtype == QuestionType.SINGLE:
        try:
            chosen = int(answer)
        except Exception:
            return False, None
        correct_ids = [o.id for o in options if o.is_correct]
        return (chosen in correct_ids), correct_ids

    if qtype == QuestionType.MULTIPLE:
        if not isinstance(answer, list):
            return False, None
        try:
            chosen_set = {int(x) for x in answer}
        except Exception:
            return False, None
        correct_set = {o.id for o in options if o.is_correct}
        return (chosen_set == correct_set), sorted(correct_set)

    if qtype == QuestionType.ORDERING:
        if not isinstance(answer, list):
            return False, None
        try:
            chosen_order = [int(x) for x in answer]
        except Exception:
            return False, None
        # correct_order хранится как "id1,id2,id3" или в order_index вариантов
        if question.correct_order:
            correct_order = [int(x) for x in question.correct_order.split(",") if x.strip()]
        else:
            # fallback: по order_index
            correct_order = [o.id for o in sorted(options, key=lambda o: o.order_index)]
        return (chosen_order == correct_order), correct_order

    if qtype == QuestionType.MATCHING:
        # answer = {left_id: right_id}
        if not isinstance(answer, dict):
            return False, None
        # Правильные пары: для простоты считаем, что left и right имеют общий order_index
        # или что right.is_correct == True и left связан через match_side.
        lefts = [o for o in options if o.match_side == "left"]
        rights = [o for o in options if o.match_side == "right"]

        # В текущем seed правильная пара определяется одинаковым order_index
        rights_by_order = {o.order_index: o.id for o in rights}
        expected = {}
        for l in lefts:
            r_id = rights_by_order.get(l.order_index)
            if r_id is not None:
                expected[l.id] = r_id

        try:
            chosen = {int(k): int(v) for k, v in answer.items()}
        except Exception:
            return False, None
        return (chosen == expected), list(expected.keys())

    if qtype == QuestionType.DRAG_DROP:
        # answer = {option_id: category}
        if not isinstance(answer, dict):
            return False, None
        expected = {o.id: o.category for o in options if o.category}
        try:
            chosen = {int(k): str(v) for k, v in answer.items()}
        except Exception:
            return False, None
        return (chosen == expected), list(expected.keys())

    if qtype == QuestionType.NUMERIC:
        if question.correct_value is None:
            return False, None
        norm = lambda s: str(s).replace(" ", "").replace("%", "").replace("руб", "").replace("₽", "").strip()
        return (norm(answer) == norm(question.correct_value)), None

    return False, None


@router.post("/answer", response_model=AnswerResultOut)
async def submit_answer(
    data: AnswerIn,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    question = (await session.execute(
        select(Question).where(Question.id == data.question_id)
    )).scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=404, detail="Вопрос не найден")

    is_correct, correct_ids = await _check_answer(session, question, data.answer)

    # upsert прогресса по (user_id, question_id)
    existing = (await session.execute(
        select(Progress).where(
            Progress.user_id == current_user.id,
            Progress.question_id == question.id,
        )
    )).scalar_one_or_none()

    answer_str = json.dumps(data.answer, ensure_ascii=False)

    if existing:
        existing.answer = answer_str
        existing.is_correct = is_correct
        existing.attempts += 1
        existing.quest_id = question.quest_id
    else:
        session.add(Progress(
            user_id=current_user.id,
            quest_id=question.quest_id,
            question_id=question.id,
            answer=answer_str,
            is_correct=is_correct,
            attempts=1,
        ))

    await session.commit()
    return AnswerResultOut(
        is_correct=is_correct,
        explanation=question.explanation or None,
        correct_option_ids=correct_ids,
    )


@router.post("/quest/{quest_id}/complete", response_model=QuestCompleteOut)
async def complete_quest(
    quest_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    quest = (await session.execute(
        select(Quest).where(Quest.id == quest_id)
    )).scalar_one_or_none()
    if not quest:
        raise HTTPException(status_code=404, detail="Квест не найден")

    total = len(quest.questions) if quest.questions else 0
    if total == 0:
        # подгрузим вопросы отдельно
        from app.models import Question as Q
        total = len((await session.execute(select(Q).where(Q.quest_id == quest_id))).scalars().all())

    progresses = (await session.execute(
        select(Progress).where(
            Progress.user_id == current_user.id,
            Progress.quest_id == quest_id,
        )
    )).scalars().all()

    correct_count = sum(1 for p in progresses if p.is_correct)
    completed = correct_count == total and total > 0

    return QuestCompleteOut(
        quest_id=quest_id,
        completed=completed,
        correct_count=correct_count,
        total_questions=total,
    )


@router.get("/map/{map_id}", response_model=list[ProgressOut])
async def progress_by_map(
    map_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    # прогресс по всем квестам карты
    quest_ids = [q.id for q in (await session.execute(
        select(Quest).where(Quest.map_id == map_id)
    )).scalars().all()]
    if not quest_ids:
        return []
    progresses = (await session.execute(
        select(Progress).where(
            Progress.user_id == current_user.id,
            Progress.quest_id.in_(quest_ids),
        )
    )).scalars().all()
    return progresses


@router.get("/quest/{quest_id}", response_model=list[ProgressOut])
async def progress_by_quest(
    quest_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    progresses = (await session.execute(
        select(Progress).where(
            Progress.user_id == current_user.id,
            Progress.quest_id == quest_id,
        )
    )).scalars().all()
    return progresses