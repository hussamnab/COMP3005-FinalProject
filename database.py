
import os
from contextlib import contextmanager

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from models import Base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres@localhost/health_club_db",
)

engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


@contextmanager
def get_session():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db():
    """Create tables, then create view, trigger, and index."""
    Base.metadata.create_all(bind=engine)

    with engine.begin() as conn:
        # VIEW
        conn.execute(text(
            """
            CREATE OR REPLACE VIEW member_dashboard_view AS
            SELECT
                m.id AS member_id,
                m.name AS member_name,
                hm.weight AS latest_weight,
                hm.heart_rate AS latest_heart_rate,
                hm.recorded_at AS last_metric_time,
                COALESCE(cr.count_classes, 0) AS total_classes_attended
            FROM members m
            LEFT JOIN LATERAL (
                SELECT h.*
                FROM health_metrics h
                WHERE h.member_id = m.id
                ORDER BY h.recorded_at DESC
                LIMIT 1
            ) hm ON TRUE
            LEFT JOIN (
                SELECT member_id, COUNT(*) AS count_classes
                FROM class_registrations
                GROUP BY member_id
            ) cr ON cr.member_id = m.id;
            """
        ))

        # TRIGGER FUNCTION
        conn.execute(text(
            """
            CREATE OR REPLACE FUNCTION update_invoice_status()
            RETURNS TRIGGER AS $$
            BEGIN
                UPDATE invoices
                SET status = CASE
                    WHEN (SELECT COALESCE(SUM(amount), 0)
                          FROM payments
                          WHERE invoice_id = NEW.invoice_id) >= total_amount
                        THEN 'PAID'
                    ELSE 'PARTIAL'
                END
                WHERE id = NEW.invoice_id;
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql;
            """
        ))

        # TRIGGER
        conn.execute(text("DROP TRIGGER IF EXISTS trg_update_invoice_status ON payments;"))
        conn.execute(text(
            """
            CREATE TRIGGER trg_update_invoice_status
            AFTER INSERT ON payments
            FOR EACH ROW
            EXECUTE FUNCTION update_invoice_status();
            """
        ))

        # INDEX
        conn.execute(text(
            """CREATE INDEX IF NOT EXISTS idx_fitnessclass_start_time ON fitness_classes (start_time);"""
        ))
