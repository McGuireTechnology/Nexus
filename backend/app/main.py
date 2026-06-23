import os

from fastapi import FastAPI
import psycopg

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI"}


@app.get("/health")
def health_check():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        return {"status": "ok", "database": "not configured"}

    with psycopg.connect(database_url, connect_timeout=3) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()

    return {"status": "ok", "database": "ok"}
