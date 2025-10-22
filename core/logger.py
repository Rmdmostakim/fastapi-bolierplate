import logging
import os
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from datetime import datetime
from core.config import config

# Determine log level based on environment
env = config("app.env", "development")
if env == "development":
    log_level = logging.DEBUG
elif env == "staging":
    log_level = logging.INFO
elif env == "production":
    log_level = logging.WARNING
else:
    log_level = logging.INFO

# Create logger
log = logging.getLogger("fastapi_app")
log.setLevel(log_level)

# Clear existing handlers
if log.hasHandlers():
    log.handlers.clear()

log_storage = config("log.storage")
log_stack = config("log.stack")  # single, daily, rotating

# --- Helper function to create directory ---
def ensure_log_dir(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path

# --- FILE-BASED LOGGING ---
if log_storage == "file":
    file_path = config("log.file.path", "./storage/logs/app.log")
    ensure_log_dir(file_path)
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    if log_stack == "single":
        handler = logging.FileHandler(file_path, encoding="utf-8")
        handler.setFormatter(formatter)
        log.addHandler(handler)

    elif log_stack == "daily":
        filename = os.path.join(
            os.path.dirname(file_path),
            f"{os.path.splitext(os.path.basename(file_path))[0]}-{datetime.now().strftime('%Y-%m-%d')}.log"
        )
        handler = TimedRotatingFileHandler(
            filename=filename,
            when="midnight",
            interval=1,
            backupCount=config("log.file.backup_count", 7),
            encoding="utf-8",
            utc=True
        )
        handler.setFormatter(formatter)
        log.addHandler(handler)

    elif log_stack == "rotating":
        handler = RotatingFileHandler(
            filename=file_path,
            maxBytes=config("log.file.max_size", 10_000_000),
            backupCount=config("log.file.backup_count", 7),
            encoding="utf-8"
        )
        handler.setFormatter(formatter)
        log.addHandler(handler)

# --- STDOUT LOGGING ---
elif log_storage == "stdout":
    stream_handler = logging.StreamHandler()
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    stream_handler.setFormatter(formatter)
    log.addHandler(stream_handler)

# --- DATABASE LOGGING ---
elif log_storage == "database":
    from sqlalchemy import create_engine, Table, Column, Integer, String, MetaData, Text, DateTime
    from sqlalchemy.sql import func

    db_conn = config("log.database.connection")
    table_name = config("log.database.table", "logs")

    engine = create_engine(db_conn)
    metadata = MetaData()

    logs_table = Table(
        table_name, metadata,
        Column("id", Integer, primary_key=True),
        Column("level", String(50)),
        Column("message", Text),
        Column("created_at", DateTime, server_default=func.now())
    )
    metadata.create_all(engine)

    class DBHandler(logging.Handler):
        def emit(self, record):
            msg = self.format(record)
            level_name = record.levelname
            # Skip logs below current env level
            if record.levelno < log_level:
                return
            with engine.connect() as conn:
                conn.execute(logs_table.insert().values(level=level_name, message=msg))

    db_handler = DBHandler()
    formatter = logging.Formatter("%(message)s")
    db_handler.setFormatter(formatter)
    log.addHandler(db_handler)

# --- FALLBACK ---
if not log.handlers:
    log.addHandler(logging.StreamHandler())
