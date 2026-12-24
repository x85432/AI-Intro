"""Check real pandas/SQLAlchemy behavior with an in-memory SQLite database."""
import importlib.util
import json
from pathlib import Path
import platform
import sqlite3

import numpy
import pandas
import sqlalchemy


def main():
    path = Path(__file__).parent / "input" / "database.py"
    spec = importlib.util.spec_from_file_location("database_case", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    engine = sqlalchemy.create_engine("sqlite:///:memory:")
    records = []
    operations = (
        ("adapted_consumer", lambda: module.SQLDatabase(engine).execute("SELECT 42 AS value").fetchall()),
        ("pandas_read_sql", lambda: pandas.read_sql("SELECT 42 AS value", engine).values.tolist()),
    )
    try:
        for name, operation in operations:
            record = {"operation": name}
            try:
                record["rows"] = [list(row) for row in operation()]
            except Exception as error:
                record.update(error_type=type(error).__name__, error=str(error))
            records.append(record)
    finally:
        engine.dispose()

    report = {
        "python": platform.python_version(),
        "pandas": pandas.__version__,
        "numpy": numpy.__version__,
        "sqlalchemy": sqlalchemy.__version__,
        "sqlite": sqlite3.sqlite_version,
        "scope": "Real libraries; local in-memory SQLite; no external database",
        "records": records,
    }
    print(json.dumps(report, indent=2))
    if sqlalchemy.__version__ == "1.4.46":
        assert all(record.get("rows") == [[42]] for record in records), report
    elif sqlalchemy.__version__ == "2.0.0":
        assert all(
            record.get("error_type") == "AttributeError"
            and "OptionEngine" in record.get("error", "")
            and "execute" in record.get("error", "")
            for record in records
        ), report
    else:
        raise SystemExit("Use SQLAlchemy 1.4.46 or 2.0.0 for this historical comparison")


if __name__ == "__main__":
    main()
