# Contributing

Use Python 3.12 and run `uv sync --locked` from the repository root. Keep feature names and date semantics explicit. Any change to the forecast horizon, selection metric, eligibility rule or split boundaries starts a new experiment protocol. Report results on identical target rows for every comparison.

Run `uv run pytest --cov=aerocast`, `uv run mypy aerocast`, `uv run ruff check aerocast tests scripts` and `uv run bandit -r aerocast -ll`. Use generated fixtures exclusively for CI. Update the model card and data card when their contracts change. For dependency changes regenerate uv.lock and export requirements.txt using the command at its top.
