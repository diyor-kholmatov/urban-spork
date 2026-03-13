from sqlalchemy.orm import Session

from app.db.models import Category, CategoryKind

DEFAULT_CATEGORIES = [
    ("transport", CategoryKind.EXPENSE, "Transport", "Транспорт", "Transport"),
    ("food", CategoryKind.EXPENSE, "Food", "Еда", "Ovqat"),
    ("housing", CategoryKind.EXPENSE, "Housing", "Жилье", "Uy-joy"),
    ("utilities", CategoryKind.EXPENSE, "Utilities", "Коммунальные", "Kommunal"),
    ("health", CategoryKind.EXPENSE, "Health", "Здоровье", "Sog'liq"),
    ("shopping", CategoryKind.EXPENSE, "Shopping", "Покупки", "Xarid"),
    ("education", CategoryKind.EXPENSE, "Education", "Образование", "Ta'lim"),
    ("entertainment", CategoryKind.EXPENSE, "Entertainment", "Развлечения", "Ko'ngilochar"),
    ("travel", CategoryKind.EXPENSE, "Travel", "Путешествия", "Sayohat"),
    ("other_expense", CategoryKind.EXPENSE, "Other", "Другое", "Boshqa"),
    ("salary", CategoryKind.INCOME, "Salary", "Зарплата", "Maosh"),
    ("freelance", CategoryKind.INCOME, "Freelance", "Фриланс", "Frilans"),
    ("business", CategoryKind.INCOME, "Business", "Бизнес", "Biznes"),
    ("gift", CategoryKind.INCOME, "Gift", "Подарок", "Sovg'a"),
    ("transfer", CategoryKind.INCOME, "Transfer", "Перевод", "O'tkazma"),
    ("other_income", CategoryKind.INCOME, "Other", "Другое", "Boshqa"),
]


def seed_categories(db: Session):
    existing = {row.code for row in db.query(Category).all()}
    for code, kind, name_en, name_ru, name_uz in DEFAULT_CATEGORIES:
        if code in existing:
            continue
        db.add(
            Category(
                code=code,
                kind=kind,
                name_en=name_en,
                name_ru=name_ru,
                name_uz=name_uz,
                is_active=1,
            )
        )
    db.commit()
