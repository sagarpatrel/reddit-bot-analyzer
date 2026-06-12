from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from app.db.database import engine
from app.models.models import Base

from app.routes.user import router as user_router

Base.metadata.create_all(bind=engine)


def ensure_user_insight_columns():
    inspector = inspect(engine)

    if "user_insights" not in inspector.get_table_names():
        return

    existing_columns = {
        column["name"]
        for column in inspector.get_columns("user_insights")
    }
    columns_to_add = {
        "predicted_location": "VARCHAR",
        "predicted_company": "VARCHAR",
    }

    with engine.begin() as connection:
        for column_name, column_type in columns_to_add.items():
            if column_name not in existing_columns:
                connection.execute(
                    text(
                        f"ALTER TABLE user_insights "
                        f"ADD COLUMN {column_name} {column_type}"
                    )
                )


ensure_user_insight_columns()

app = FastAPI(title="Reddit Insights API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router)


@app.get("/")
def home():
    return {
        "message": "Reddit Insights API Running"
    }
