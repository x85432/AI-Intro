"""Verify the adapted consumer with local response doubles; no database access."""
import importlib.util
import json
from pathlib import Path


def main():
    path = Path(__file__).parent / "input" / "lookup.py"
    spec = importlib.util.spec_from_file_location("lookup_case", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    class Connection:
        def __init__(self, value):
            self.value = value

        def sql_query(self, query):
            return [{"": self.value}]

    results = []
    for value in ("EXAMPLE\\alice", "NULL", None, "alice"):
        record = {"input": value}
        try:
            record["result"] = module.collect_names(Connection(value), "unused", "EXAMPLE")
        except (AttributeError, IndexError) as error:
            record.update(error_type=type(error).__name__, error=str(error))
        results.append(record)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
