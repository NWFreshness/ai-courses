.PHONY: check test fixtures demo
check: fixtures test
fixtures:
	uv run scripts/check_fixtures.py
test:
	uv run --extra dev pytest -q
demo:
	uv run python -m sentinel.cli fixtures/inc-001 --stub demo/inc-001.json
