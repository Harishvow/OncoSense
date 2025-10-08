# ============================================================
# database.py — OncoSense (SQLAlchemy 2.x compatible, safe import)
# ============================================================

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# --------------------------------------------
# 1️⃣ Base Class (New in SQLAlchemy 2.0)
# --------------------------------------------
class Base(DeclarativeBase):
    pass


# --------------------------------------------
# 2️⃣ Database Engine (SQLite)
# --------------------------------------------
DATABASE_URL = "sqlite:///./database.db"

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# --------------------------------------------
# 3️⃣ Dependency for FastAPI Routes
# --------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --------------------------------------------
# 4️⃣ Auto Schema Migration (Missing Columns)
# --------------------------------------------
def auto_add_missing_columns():
    """
    Detects if any new columns were added to models.py
    and adds them to existing SQLite tables automatically.
    Works with SQLAlchemy 2.x.
    """
    import models  # ✅ Safe import here
    insp = inspect(engine)

    with engine.connect() as conn:
        for model_class in Base.registry.mappers:
            model = model_class.class_
            if not hasattr(model, "__tablename__"):
                continue

            table_name = model.__tablename__
            model_columns = {col.name for col in model.__table__.columns}

            try:
                existing_cols = {col["name"] for col in insp.get_columns(table_name)}
            except Exception:
                existing_cols = set()

            missing = model_columns - existing_cols
            for col_name in missing:
                col_obj = model.__table__.columns[col_name]
                col_type = str(col_obj.type)
                alter_sql = f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_type}"
                try:
                    conn.execute(text(alter_sql))
                    print(f"🟢 Added missing column '{col_name}' → {table_name}")
                except Exception as e:
                    print(f"⚠️ Skipped adding {col_name} ({table_name}): {e}")


# --------------------------------------------
# 5️⃣ Initialize DB (Lazy Import to Avoid Circular Import)
# --------------------------------------------
def init_db():
    import models  # lazy import to register models
    Base.metadata.create_all(bind=engine)
    auto_add_missing_columns()
    print("✅ Database initialized & schema verified.")
