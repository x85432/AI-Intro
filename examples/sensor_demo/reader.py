import csv
import json
import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path


MAX_READINGS = 100
ALERT_TEMPERATURE = 30.0


def load_readings():
    source = Path(os.environ["SENSOR_DATA_PATH"])
    with source.open(encoding="utf-8") as stream:
        payload = json.load(stream)
    return payload["readings"][:MAX_READINGS]


def normalize_reading(record):
    return {
        "device_id": record["device_id"],
        "measured_at": datetime.strptime(record["timestamp"], "%Y-%m-%d %H:%M:%S"),
        "temperature": float(record["value"]),
    }


def group_by_device(readings):
    groups = defaultdict(list)
    for record in readings:
        reading = normalize_reading(record)
        groups[reading["device_id"]].append(reading)
    return groups


def summarize_device(device_id, readings):
    first = readings[0]
    latest = readings[-1]
    elapsed_minutes = (
        latest["measured_at"] - first["measured_at"]
    ).total_seconds() / 60
    temperatures = [reading["temperature"] for reading in readings]
    change = latest["temperature"] - first["temperature"]
    return {
        "device_id": device_id,
        "sample_count": len(readings),
        "latest_at": latest["measured_at"].strftime("%Y-%m-%d %H:%M:%S"),
        "latest_c": latest["temperature"],
        "average_c": round(sum(temperatures) / len(temperatures), 2),
        "change_c_per_minute": round(change / elapsed_minutes, 3),
        "alert_count": sum(value > ALERT_TEMPERATURE for value in temperatures),
    }


def build_report(readings):
    groups = group_by_device(readings)
    devices = []
    for device_id, records in groups.items():
        if len(records) < 2:
            continue
        devices.append(summarize_device(device_id, records))
    return {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "sample_count": len(readings),
        "device_count": len(devices),
        "devices": devices,
    }


def write_report(report):
    destination = Path(os.environ["SENSOR_REPORT_DIR"]) / "sensor_report.csv"
    columns = [
        "device_id", "sample_count", "latest_at", "latest_c", "average_c",
        "change_c_per_minute", "alert_count",
    ]
    with destination.open("w", encoding="utf-8", newline="") as stream:
        output = csv.DictWriter(stream, fieldnames=columns)
        output.writeheader()
        output.writerows(report["devices"])
    return destination


def main():
    readings = load_readings()
    report = build_report(readings)
    destination = write_report(report)
    print(f"Processed {report['sample_count']} samples for {report['device_count']} devices")
    print(f"Report: {destination}")


if __name__ == "__main__":
    main()
