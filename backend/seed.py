import asyncio
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext

from app.database import AsyncSessionLocal, engine, Base
from app.enums import Grade, QuestionType, Role
from app.models import (
    AnswerOption,
    Map,
    Quest,
    Question,
    User,
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def get_or_create(session: AsyncSession, model, defaults: dict[str, Any] | None = None, **filters):
    stmt = select(model).filter_by(**filters)
    obj = (await session.execute(stmt)).scalar_one_or_none()
    if obj:
        return obj
    obj = model(**filters, **(defaults or {}))
    session.add(obj)
    await session.flush()
    return obj


# ------------------------------------------------------------------
# Хелперы для вопросов
# ------------------------------------------------------------------
async def add_question(
    session: AsyncSession,
    quest: Quest,
    *,
    text: str,
    qtype: QuestionType,
    order_index: int,
    options: list[dict] | None = None,
    correct_value: str | None = None,
    correct_order: str | None = None,
    explanation: str = "",
) -> Question:
    q = Question(
        quest_id=quest.id,
        text=text,
        type=qtype,
        order_index=order_index,
        correct_value=correct_value,
        correct_order=correct_order,
        explanation=explanation,
    )
    session.add(q)
    await session.flush()

    for i, opt in enumerate(options or []):
        session.add(
            AnswerOption(
                question_id=q.id,
                text=opt["text"],
                is_correct=opt.get("is_correct", False),
                match_side=opt.get("match_side"),
                category=opt.get("category"),
                order_index=opt.get("order_index", i),
            )
        )
    await session.flush()
    return q


# ------------------------------------------------------------------
# Ступень 1: 8 класс / 1 курс
# ------------------------------------------------------------------
async def seed_grade_8(session: AsyncSession) -> None:
    m = await get_or_create(
        session,
        Map,
        grade=Grade.GRADE_8,
        defaults={
            "title": "Из грязи в князи · Блок «Основы бюджета»",
            "description": "Первая карта: бюджет, доходы и расходы, структура личного бюджета, финансовые цели.",
            "image": "first.png",
            "order_index": 1,
        },
    )

    # --- Квест 1: Основы бюджета ---
    q1 = await get_or_create(
        session, Quest, map_id=m.id, order_index=1,
        defaults={"title": "1. Основы бюджета", "description": "Что такое бюджет и зачем его вести.", "x": 12, "y": 62},
    )
    await add_question(
        session, q1,
        text="Что относится к доходам? Выберите 2 правильных ответа.",
        qtype=QuestionType.MULTIPLE, order_index=1,
        options=[
            {"text": "Покупка продуктов", "is_correct": False},
            {"text": "Оплата коммунальных услуг", "is_correct": False},
            {"text": "Продажа яблок из сада", "is_correct": True},
            {"text": "Зарплата", "is_correct": True},
        ],
        explanation="Доходы — это то, что приходит: зарплата, продажа яблок. Покупка продуктов и коммуналка — расходы.",
    )
    await add_question(
        session, q1,
        text="Соедини элементы в соответствии с примерами.",
        qtype=QuestionType.MATCHING, order_index=2,
        options=[
            {"text": "Расход", "match_side": "left", "order_index": 0},
            {"text": "Доход", "match_side": "left", "order_index": 1},
            {"text": "Сбережения", "match_side": "left", "order_index": 2},
            {"text": "Коммунальные услуги", "match_side": "right", "order_index": 0},
            {"text": "Зарплата", "match_side": "right", "order_index": 1},
            {"text": "Депозит в банке", "match_side": "right", "order_index": 2},
        ],
        explanation="Расход → коммунальные услуги; доход → зарплата; сбережения → депозит в банке.",
    )
    await add_question(
        session, q1,
        text="Почему важно вести учёт расходов?",
        qtype=QuestionType.SINGLE, order_index=3,
        options=[
            {"text": "Чтобы скрывать свои деньги от семьи", "is_correct": False},
            {"text": "Чтобы тратить все деньги без оглядки", "is_correct": False},
            {"text": "Чтобы следить за достижением финансовых целей", "is_correct": True},
        ],
    )
    await add_question(
        session, q1,
        text="Найди неверное утверждение:",
        qtype=QuestionType.SINGLE, order_index=4,
        options=[
            {"text": "Доходы и расходы должны быть сбалансированы", "is_correct": False},
            {"text": "Тратить больше, чем зарабатываешь, – это нормально", "is_correct": True},
            {"text": "Сбережения помогают в экстренных ситуациях", "is_correct": False},
        ],
        explanation="Тратить больше, чем зарабатываешь, — это не нормально, это путь в долги.",
    )
    await add_question(
        session, q1,
        text="Какой товар обойдётся дешевле? Сравните два варианта и выберите более выгодный по итоговой стоимости.",
        qtype=QuestionType.SINGLE, order_index=5,
        options=[
            {"text": "Товар за 15 000 руб со скидкой 30% → 10 500 руб", "is_correct": True},
            {"text": "Товар за 20 000 руб со скидкой 40% → 12 000 руб", "is_correct": False},
        ],
        explanation="15 000 × 0,7 = 10 500; 20 000 × 0,6 = 12 000. Выгоднее первый.",
    )

    # --- Квест 2: Доходы и расходы ---
    q2 = await get_or_create(
        session, Quest, map_id=m.id, order_index=2,
        defaults={"title": "2. Доходы и расходы", "description": "Обязательные и необязательные, постоянные и переменные расходы.", "x": 45, "y": 80},
    )
    await add_question(
        session, q2,
        text="Выбери, что относится к обязательным расходам:",
        qtype=QuestionType.SINGLE, order_index=1,
        options=[
            {"text": "Покупка билетов в кино", "is_correct": False},
            {"text": "Оплата коммунальных услуг", "is_correct": True},
            {"text": "Подписка на игровой сервис", "is_correct": False},
            {"text": "Покупка новых кроссовок", "is_correct": False},
        ],
    )
    await add_question(
        session, q2,
        text="Соедини элементы в соответствии с примерами.",
        qtype=QuestionType.MATCHING, order_index=2,
        options=[
            {"text": "Обязательный расход", "match_side": "left", "order_index": 0},
            {"text": "Источник дохода", "match_side": "left", "order_index": 1},
            {"text": "Переменный расход", "match_side": "left", "order_index": 2},
            {"text": "Квартплата", "match_side": "right", "order_index": 0},
            {"text": "Продажа овощей", "match_side": "right", "order_index": 1},
            {"text": "Покупка продуктов", "match_side": "right", "order_index": 2},
        ],
    )
    await add_question(
        session, q2,
        text="Расположи шаги составления бюджета.",
        qtype=QuestionType.ORDERING, order_index=3,
        options=[
            {"text": "Поставить цель для накопления", "order_index": 0},
            {"text": "Оптимизировать расходы", "order_index": 1},
            {"text": "Максимизировать доходы", "order_index": 2},
        ],
        correct_order="0,1,2",
        explanation="Сначала цель, затем оптимизация расходов, затем максимизация доходов.",
    )
    await add_question(
        session, q2,
        text="Какие расходы можно отнести к постоянным? Выберите 3 правильных ответа.",
        qtype=QuestionType.MULTIPLE, order_index=4,
        options=[
            {"text": "Оплата сотовой связи", "is_correct": True},
            {"text": "Оплата ежемесячного платежа по кредиту", "is_correct": True},
            {"text": "Поход в кино", "is_correct": False},
            {"text": "Карманные расходы", "is_correct": False},
            {"text": "Оплата интернет-услуг", "is_correct": True},
        ],
    )
    await add_question(
        session, q2,
        text="Ты получаешь 18 000 руб в месяц. Обязательные расходы – 8 000 руб. Ты хочешь купить велосипед за 24 000 руб и шлем за 3 000 руб. Сколько целых месяцев понадобится, если ты откладываешь всё, что остаётся после обязательных расходов?",
        qtype=QuestionType.SINGLE, order_index=5,
        options=[
            {"text": "3 месяца", "is_correct": True},
            {"text": "1 месяц", "is_correct": False},
            {"text": "4 месяца", "is_correct": False},
            {"text": "2 месяца", "is_correct": False},
        ],
        explanation="18 000 − 8 000 = 10 000/мес; 27 000 / 10 000 = 2,7 → 3 месяца.",
    )

    # --- Квест 3: Структура личного бюджета ---
    q3 = await get_or_create(
        session, Quest, map_id=m.id, order_index=3,
        defaults={"title": "3. Структура личного бюджета", "description": "Доходы, расходы, сбережения и резерв. Правило 50–30–20.", "x": 72, "y": 45},
    )
    await add_question(
        session, q3,
        text="Что такое сбережения?",
        qtype=QuestionType.SINGLE, order_index=1,
        options=[
            {"text": "Деньги, отложенные на будущие цели", "is_correct": True},
            {"text": "Весь полученный доход", "is_correct": False},
            {"text": "Оплата коммунальных услуг", "is_correct": False},
        ],
    )
    await add_question(
        session, q3,
        text="Найди неверное утверждение:",
        qtype=QuestionType.SINGLE, order_index=2,
        options=[
            {"text": "Расходы должны быть меньше доходов", "is_correct": False},
            {"text": "Сбережения – это деньги, которые нельзя трогать никогда", "is_correct": True},
            {"text": "Резерв можно использовать на незапланированные медицинские траты", "is_correct": False},
        ],
    )
    await add_question(
        session, q3,
        text="Выбери, какая покупка выгоднее. Сравните два варианта и выберите более выгодный по итоговой стоимости.",
        qtype=QuestionType.SINGLE, order_index=3,
        options=[
            {"text": "120 000 руб со скидкой 30% → 84 000 руб", "is_correct": True},
            {"text": "100 000 руб со скидкой 10% → 90 000 руб", "is_correct": False},
        ],
    )
    await add_question(
        session, q3,
        text="Если 25% от дохода 40 000 руб откладывается, сколько накопится через 8 месяцев?",
        qtype=QuestionType.SINGLE, order_index=4,
        options=[
            {"text": "60 000 руб", "is_correct": False},
            {"text": "100 000 руб", "is_correct": False},
            {"text": "80 000 руб", "is_correct": True},
        ],
        explanation="40 000 × 25% = 10 000/мес × 8 = 80 000.",
    )
    await add_question(
        session, q3,
        text="Ежемесячный доход – 500 000 руб. Распредели: 40% на обязательные расходы, 30% на сбережения, 10% на резерв, 20% на желания. Какая сумма накопится за 3 месяца (сбережения)?",
        qtype=QuestionType.NUMERIC, order_index=5,
        correct_value="450000",
        explanation="30% от 500 000 = 150 000/мес × 3 = 450 000.",
    )

    # --- Квест 4: Финансовые цели и приоритеты ---
    q4 = await get_or_create(
        session, Quest, map_id=m.id, order_index=4,
        defaults={"title": "4. Финансовые цели и приоритеты", "description": "Краткосрочные и долгосрочные цели, приоритеты, сроки.", "x": 88, "y": 20},
    )
    await add_question(
        session, q4,
        text="Выбери краткосрочную финансовую цель:",
        qtype=QuestionType.SINGLE, order_index=1,
        options=[
            {"text": "Купить дом", "is_correct": False},
            {"text": "Оплатить поездку на выходные", "is_correct": True},
            {"text": "Накопить на мотоцикл", "is_correct": False},
        ],
    )
    await add_question(
        session, q4,
        text="Соедини элементы в соответствии с примерами.",
        qtype=QuestionType.MATCHING, order_index=2,
        options=[
            {"text": "Долгосрочная цель", "match_side": "left", "order_index": 0},
            {"text": "Краткосрочная цель", "match_side": "left", "order_index": 1},
            {"text": "Приоритет", "match_side": "left", "order_index": 2},
            {"text": "Накопление на образование", "match_side": "right", "order_index": 0},
            {"text": "Покупка билетов в кино", "match_side": "right", "order_index": 1},
            {"text": "Сначала создать резервный фонд, потом копить на телефон", "match_side": "right", "order_index": 2},
        ],
    )
    await add_question(
        session, q4,
        text="Расставь действия при планировании финансовых целей.",
        qtype=QuestionType.ORDERING, order_index=3,
        options=[
            {"text": "Определить приоритеты", "order_index": 0},
            {"text": "Определить сроки (краткосрочные или долгосрочные)", "order_index": 1},
            {"text": "Определить сумму, которую нужно накопить", "order_index": 2},
            {"text": "Начать откладывать", "order_index": 3},
        ],
        correct_order="0,1,2,3",
    )
    await add_question(
        session, q4,
        text="Найди неверное утверждение:",
        qtype=QuestionType.SINGLE, order_index=4,
        options=[
            {"text": "Все цели можно достичь, используя деньги без плана", "is_correct": True},
            {"text": "Приоритеты можно менять в зависимости от обстоятельств", "is_correct": False},
            {"text": "Долгосрочные цели требуют больше времени и средств", "is_correct": False},
        ],
    )
    await add_question(
        session, q4,
        text="Ежемесячный доход – 25 000 руб, обязательные расходы – 10 000 руб. Остаётся 15 000 руб. Нужно накопить: билет на фестиваль – 10 000 руб (через 2 месяца), телефон – 60 000 руб (через 6 месяцев). Сколько нужно откладывать в месяц на каждую цель и хватит ли денег, чтобы успеть к обоим срокам?",
        qtype=QuestionType.NUMERIC, order_index=5,
        correct_value="5000",  # откладывать на фестиваль в месяц
        explanation="Фестиваль: 10 000 / 2 = 5 000/мес (первые 2 мес). Телефон: 2×10 000 + 4×15 000 = 80 000 ≥ 60 000. Обе цели достижимы.",
    )


# ------------------------------------------------------------------
# Заглушки для ступеней 2–4 (дополните по тому же шаблону)
# ------------------------------------------------------------------
async def seed_grade_9(session: AsyncSession) -> None:
    m = await get_or_create(
        session, Map, grade=Grade.GRADE_9,
        defaults={
            "title": "Из грязи в князи · Блок «Инвестиции»",
            "description": "Вторая карта: основы инвестирования, виды инвестиций, риск и доходность, баланс бюджета.",
            "image": "second.png",
            "order_index": 2,
        },
    )
    q1 = await get_or_create(
        session, Quest, map_id=m.id, order_index=1,
        defaults={"title": "1. Основы инвестирования", "description": "Что такое инвестиции и чем они отличаются от сбережений.", "x": 15, "y": 75},
    )
    # Пример вопроса (остальные добавьте аналогично seed_grade_8)
    await add_question(
        session, q1,
        text="Что отличает инвестиции от сбережений?",
        qtype=QuestionType.SINGLE, order_index=1,
        options=[
            {"text": "Сбережения в наличных деньгах всегда приносят доход", "is_correct": False},
            {"text": "Инвестиции предполагают риск и получение дохода", "is_correct": True},
            {"text": "Инвестиции и сбережения одно и то же", "is_correct": False},
        ],
    )


async def seed_grade_10(session: AsyncSession) -> None:
    m = await get_or_create(
        session, Map, grade=Grade.GRADE_10,
        defaults={
            "title": "Из грязи в князи · Блок «Риски и портфель»",
            "description": "Третья карта: финансовые риски, риски личного и семейного бюджета, инвестиционный портфель, факторы решений.",
            "image": "third.png",
            "order_index": 3,
        },
    )
    q1 = await get_or_create(
        session, Quest, map_id=m.id, order_index=1,
        defaults={"title": "1. Понятие и классификация финансовых рисков", "description": "Что такое риск и какие бывают риски.", "x": 10, "y": 70},
    )
    await add_question(
        session, q1,
        text="Что наиболее точно описывает финансовый риск?",
        qtype=QuestionType.SINGLE, order_index=1,
        options=[
            {"text": "Возможность отклонения реального результата от ожидаемого", "is_correct": True},
            {"text": "Ситуация, когда все результаты заранее известны", "is_correct": False},
            {"text": "Любое повышение доходов за короткий срок", "is_correct": False},
            {"text": "Изменение финансового плана без последствий", "is_correct": False},
        ],
    )


async def seed_grade_11(session: AsyncSession) -> None:
    m = await get_or_create(
        session, Map, grade=Grade.GRADE_11,
        defaults={
            "title": "Из грязи в князи · Блок «Инфляция и финансовая безопасность»",
            "description": "Четвёртая карта: инфляционные и валютные риски, методы снижения рисков, финансовая безопасность, практические кейсы.",
            "image": "fourth.png",
            "order_index": 4,
        },
    )
    q1 = await get_or_create(
        session, Quest, map_id=m.id, order_index=1,
        defaults={"title": "1. Инфляционные и валютные риски", "description": "Как инфляция и курс валют влияют на деньги.", "x": 12, "y": 72},
    )
    await add_question(
        session, q1,
        text="Что описывает инфляционный риск?",
        qtype=QuestionType.SINGLE, order_index=1,
        options=[
            {"text": "Стабильные цены на протяжении года", "is_correct": False},
            {"text": "Снижение покупательной способности", "is_correct": True},
            {"text": "Фиксированная ставка по кредиту", "is_correct": False},
        ],
    )


# ------------------------------------------------------------------
# Пользователи
# ------------------------------------------------------------------
async def seed_users(session: AsyncSession) -> None:
    await get_or_create(
        session, User,
        login="admin",
        defaults={
            "password_hash": pwd_context.hash("admin123"),
            "age": 30,
            "grade": Grade.COURSE_4,
            "role": Role.ADMIN,
            "onboarding_completed": True,
        },
    )
    await get_or_create(
        session, User,
        login="student8",
        defaults={
            "password_hash": pwd_context.hash("student123"),
            "age": 14,
            "grade": Grade.GRADE_8,
            "role": Role.USER,
            "onboarding_completed": True,
        },
    )


async def main() -> None:
    async with AsyncSessionLocal() as session:
        await seed_users(session)
        await seed_grade_8(session)
        await seed_grade_9(session)
        await seed_grade_10(session)
        await seed_grade_11(session)
        await session.commit()
    await engine.dispose()
    print("Seed completed.")


if __name__ == "__main__":
    asyncio.run(main())