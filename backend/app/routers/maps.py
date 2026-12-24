from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..database import get_session
from ..enums import Grade
from ..models import Map, Quest
from ..schemas import MapOut, MapShortOut, QuestOut

router = APIRouter(prefix="/api", tags=["maps"])


@router.get("/maps", response_model=list[MapShortOut])
async def list_maps(session: AsyncSession = Depends(get_session)):
    maps = (await session.execute(select(Map).order_by(Map.order_index))).scalars().all()
    return maps


@router.get("/maps/by-grade/{grade}", response_model=MapOut)
async def get_map_by_grade(grade: Grade, session: AsyncSession = Depends(get_session)):
    stmt = (
        select(Map)
        .where(Map.grade == grade)
        .options(selectinload(Map.quests).selectinload(Quest.questions).selectinload("*"))
    )
    # Явная загрузка options:
    from app.models import Question, AnswerOption
    stmt = (
        select(Map)
        .where(Map.grade == grade)
        .options(
            selectinload(Map.quests)
            .selectinload(Quest.questions)
            .selectinload(Question.options)
        )
    )
    m = (await session.execute(stmt)).scalar_one_or_none()
    if not m:
        raise HTTPException(status_code=404, detail="Карта для этой ступени не найдена")
    return m


@router.get("/maps/{map_id}", response_model=MapOut)
async def get_map(map_id: int, session: AsyncSession = Depends(get_session)):
    from app.models import Question
    stmt = (
        select(Map)
        .where(Map.id == map_id)
        .options(
            selectinload(Map.quests)
            .selectinload(Quest.questions)
            .selectinload(Question.options)
        )
    )
    m = (await session.execute(stmt)).scalar_one_or_none()
    if not m:
        raise HTTPException(status_code=404, detail="Карта не найдена")
    return m


@router.get("/quests/{quest_id}", response_model=QuestOut)
async def get_quest(quest_id: int, session: AsyncSession = Depends(get_session)):
    from app.models import Question
    stmt = (
        select(Quest)
        .where(Quest.id == quest_id)
        .options(selectinload(Quest.questions).selectinload(Question.options))
    )
    q = (await session.execute(stmt)).scalar_one_or_none()
    if not q:
        raise HTTPException(status_code=404, detail="Квест не найден")
    return q
