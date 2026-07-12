from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:////home/sharaz-sony/fast-next/workout_app.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)

    with engine.begin() as connection:
        users_table_info = connection.execute(text("PRAGMA table_info(users)")).fetchall()
        existing_user_columns = {row[1] for row in users_table_info}

        if "email" not in existing_user_columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN email VARCHAR"))
        if "is_email_verified" not in existing_user_columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN is_email_verified BOOLEAN DEFAULT 0"))
        if "otp_hash" not in existing_user_columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN otp_hash VARCHAR"))
        if "otp_created_at" not in existing_user_columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN otp_created_at DATETIME"))
        if "otp_attempts" not in existing_user_columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN otp_attempts INTEGER DEFAULT 0"))
        if "otp_send_count" not in existing_user_columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN otp_send_count INTEGER DEFAULT 0"))
        if "otp_window_start" not in existing_user_columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN otp_window_start DATETIME"))

        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_users_email ON users (email)"))

        challenges_table_info = connection.execute(text("PRAGMA table_info(challenges)")).fetchall()
        existing_challenge_columns = {row[1] for row in challenges_table_info}

        if "username" not in existing_challenge_columns:
            connection.execute(text("ALTER TABLE challenges ADD COLUMN username VARCHAR"))

        challenge_table_sql = connection.execute(
            text("SELECT sql FROM sqlite_master WHERE type='table' AND name='challenges'")
        ).scalar()
        if challenge_table_sql and "AUTOINCREMENT" not in challenge_table_sql.upper():
            connection.execute(text("ALTER TABLE challenges RENAME TO challenges_old"))
            connection.execute(
                text(
                    """
                    CREATE TABLE challenges (
                        id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        username VARCHAR NOT NULL,
                        title VARCHAR NOT NULL,
                        description VARCHAR NOT NULL,
                        created_at DATETIME NOT NULL,
                        FOREIGN KEY(user_id) REFERENCES users (id)
                    )
                    """
                )
            )
            connection.execute(
                text(
                    """
                    INSERT INTO challenges (id, user_id, username, title, description, created_at)
                    SELECT id, user_id, COALESCE(username, 'unknown'), title, description, created_at
                    FROM challenges_old
                    """
                )
            )
            connection.execute(text("DROP TABLE challenges_old"))