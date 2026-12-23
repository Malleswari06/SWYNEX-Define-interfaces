# SWYNEX Embedded Systems Internship — Task 1: Define Interfaces

## Project Overview
This repository defines the virtual sensor interface, physical measurement units, and validation pipeline for the **Simulated Sensor Monitor** project. All input files (`practice-data.csv`, `mock-input.json`) contain **synthetic practice data**.

## Repository Structure
- `interface_spec.md` — Formal schema, data types, SI units (`V`, `A`, `°C`), and valid ranges.
- `sensor_validator.py` — Python validation script mapping units and verifying interface constraints.
- `practice-data.csv` — Supplied synthetic input dataset (24 samples).
- `working-copy-data.csv` — Working copy of the input dataset preserved per project guidelines.
- `mock-input.json` — Supplied synthetic JSON telemetry input.
- `data-dictionary.csv` — Supplied base field definitions.
- `validated-output.csv` — Generated output file with mapped units, alert states, and validation flags.
- `validation-template.csv` — Completed test case verification matrix (`T01`–`T03`).
- `validation-evidence.png` — Terminal execution log screenshot.

## Original-to-Output Workflow
1. **Input Ingestion:** Reads `practice-data.csv` containing raw synthetic telemetry (`sample_id`, `timestamp`, `sensor`, `value`, `threshold`, `status`).
2. **Interface Mapping:** Assigns physical SI units (`V` for voltage, `A` for current, `°C` for temperature) per `interface_spec.md`.
3. **Constraint & Schema Validation:** Verifies non-empty fields (never silently replacing missing values), ISO-8601 timestamps, allowed enum values, and physical operating limits.
4. **Output Generation:** Writes `validated-output.csv` appending `unit`, `alert_state` (`NORMAL` vs `ALERT_EXCEEDED`), and `validation_status`.

## How to Reproduce (Setup & Execution)
1. Ensure **Python 3.8+** is installed (uses standard library only; no external dependencies required).
2. Navigate to the project folder and run the validator script:
   ```bash
   py sensor_validator.py
   ```

## Validation Test Cases

| Test ID | Test Case | Expected Result | Observed Result | Status | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T01** | Normal input | Valid interface record with unit `V` | `Valid interface record` | **PASS** | `validation-evidence.png` |
| **T02** | Missing or empty input | Rejected with missing field error | `Missing or empty field: value` | **PASS** | `validation-evidence.png` |
| **T03** | Constraint violation | Rejected for negative voltage (`-15V`) | `Constraint violation: -15.0V outside [0.0, 100.0]` | **PASS** | `validation-evidence.png` |

## Assumptions & Limitations
- **Assumptions:** Physical operating limits were standardized to `0–100 V` for voltage, `0–100 A` for current, and `-40 to 125 °C` for industrial temperature sensors since the base data dictionary listed values as fictional. Missing values are explicitly flagged rather than silently replaced.
- **Limitations:** The script validates batch CSV files offline and does not stream real-time hardware bus protocols (e.g., CAN, UART, or I2C).
-