# EnviroTrace

Local reporting utility for environmental sensor telemetry. The synthetic
fixture simulates a gateway exporting station temperatures and quality flags.
The tool emits JSON summaries for an operator dashboard without requiring
a cloud account, services, external Python packages or a real sensor.

## Run

Requires Python 3.10+ and Git. From this directory:

    python -m envirotrace report data/scenarios/irregular.json
    python -m tools.check ingest
    python -m tools.check all

The aggregation regression suite intentionally reveals the known ENV-201 defect.
The ingestion checks already pass. See docs/ENV-201.md for the requirements.

## Structure

- envirotrace/model.py — telemetry and reporting contracts
- envirotrace/ingest.py — validates CSV and sorts a station's observations
- envirotrace/aggregation.py — hourly aggregation under investigation
- envirotrace/report.py — JSON scenario loading and report assembly
- envirotrace/__main__.py — CLI
- data/scenarios/ — reproducible operator investigations
- tests/ — regression and ingestion tests
- .vscode/launch.json — debugger launch configurations
- tools/check.py — simple test command with output to stdout

## Data provenance

All station names, timestamps and values are made-up demonstration fixtures.
The source repository is a prepared starting project with a deliberately
incomplete aggregation routine. Do not represent the supplied code and tests
as implementation performed during a later recording.

## GitHub telemetry incident triage (ENV-203)

The starter includes a telemetry issue form and a read-only triage workflow
that logs its decisions. Run the local classifier tests with:
    node --test scripts/triage.test.cjs
See docs/ENV-203.md for the approved sandbox activation and verification scope.
The triage repository contains no calibration submodule or external
calibration dependency; the submodule exercise is a separate fixture.
