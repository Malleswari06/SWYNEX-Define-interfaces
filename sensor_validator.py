import csv
from datetime import datetime

SENSOR_INTERFACE = {
    "voltage": {"unit": "V", "min": 0.0, "max": 100.0},
    "current": {"unit": "A", "min": 0.0, "max": 100.0},
    "temperature": {"unit": "°C", "min": -40.0, "max": 125.0},
}

VALID_STATUSES = {"open", "pending", "closed"}

def validate_record(row):
    required_fields = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]
    
    for field in required_fields:
        if field not in row or str(row[field]).strip() == "":
            return False, f"Missing or empty field: {field}", "N/A", "ERROR"

    sensor = str(row["sensor"]).strip().lower()
    if sensor not in SENSOR_INTERFACE:
        return False, f"Unknown sensor type: {sensor}", "N/A", "ERROR"

    try:
        datetime.strptime(str(row["timestamp"]).strip(), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False, "Invalid ISO-8601 timestamp format", SENSOR_INTERFACE[sensor]["unit"], "ERROR"

    try:
        value = float(row["value"])
        threshold = float(row["threshold"])
    except ValueError:
        return False, "Non-numeric value or threshold", SENSOR_INTERFACE[sensor]["unit"], "ERROR"

    spec = SENSOR_INTERFACE[sensor]
    if not (spec["min"] <= value <= spec["max"]):
        return False, f"Constraint violation: {value}{spec['unit']} outside [{spec['min']}, {spec['max']}]", spec["unit"], "OUT_OF_RANGE"

    if str(row["status"]).strip().lower() not in VALID_STATUSES:
        return False, f"Invalid status: {row['status']}", spec["unit"], "ERROR"

    alert_state = "ALERT_EXCEEDED" if value > threshold else "NORMAL"
    return True, "Valid interface record", spec["unit"], alert_state

def process_csv(input_file, output_file):
    results = []
    with open(input_file, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            is_valid, message, unit, alert_state = validate_record(row)
            row["unit"] = unit
            row["alert_state"] = alert_state
            row["validation_status"] = "PASS" if is_valid else "FAIL"
            row["validation_message"] = message
            results.append(row)

    fieldnames = ["sample_id", "timestamp", "sensor", "value", "threshold", "unit", "status", "alert_state", "validation_status", "validation_message"]
    with open(output_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"Processed {len(results)} records -> Saved to {output_file}")

if __name__ == "__main__":
    process_csv("practice-data.csv", "validated-output.csv")

    test_cases = [
        {"test_id": "T01", "name": "Normal input", "data": {"sample_id": "SAMPLE-0001", "timestamp": "2026-01-01T08:00:00Z", "sensor": "voltage", "value": "42", "threshold": "60", "status": "open"}},
        {"test_id": "T02", "name": "Missing or empty input", "data": {"sample_id": "SAMPLE-9998", "timestamp": "2026-01-01T08:00:00Z", "sensor": "current", "value": "", "threshold": "50", "status": "open"}},
        {"test_id": "T03", "name": "Constraint violation", "data": {"sample_id": "SAMPLE-9999", "timestamp": "2026-01-01T08:00:00Z", "sensor": "voltage", "value": "-15", "threshold": "60", "status": "open"}},
    ]

    print("\n--- VALIDATION TEST SUITE RESULTS ---")
    for tc in test_cases:
        valid, msg, unit, state = validate_record(tc["data"])
        print(f"[{tc['test_id']}] {tc['name']}: Observed='{msg}' | Valid={valid}")