"""0014 adds a nullable unique reference without rewriting existing outings."""
import uuid

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from alembic.operations import Operations
from app.core.database import engine
from tests.test_outings_session_integration import _revision

pytestmark = pytest.mark.integration


def test_connector_migration_preserves_rows_and_enforces_unique_references():
    with engine.connect() as conn, conn.begin():
        schema = "connector_" + uuid.uuid4().hex
        conn.execute(sa.text(f"CREATE SCHEMA {schema}"))
        conn.execute(sa.text(f"SET LOCAL search_path TO {schema}"))
        conn.execute(sa.text("CREATE TABLE outings (id integer PRIMARY KEY)"))
        conn.execute(sa.text("INSERT INTO outings VALUES (1), (2)"))
        migration = _revision("0014_connector_ref")
        with Operations.context(MigrationContext.configure(conn)):
            migration.upgrade()
        assert conn.execute(sa.text("SELECT id, connector_ref FROM outings ORDER BY id")).all() == [(1, None), (2, None)]
        conn.execute(sa.text("UPDATE outings SET connector_ref = :r WHERE id = 1"), {"r": "a" * 22})
        with pytest.raises(sa.exc.IntegrityError), conn.begin_nested():
            conn.execute(sa.text("UPDATE outings SET connector_ref = :r WHERE id = 2"), {"r": "a" * 22})
        with Operations.context(MigrationContext.configure(conn)):
            migration.downgrade()
        assert conn.execute(sa.text("SELECT * FROM outings ORDER BY id")).all() == [(1,), (2,)]
        conn.rollback()
