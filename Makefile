.PHONY: test test-flask status

test:
	@for d in ../csv-dedup-key ../data-manifest-sha ../md-report-builder ../csv-diff-guard ../json-schema-gate; do \
		if [ -d "$$d/tests" ]; then \
			echo "=== $$d ==="; \
			(cd "$$d" && python -m unittest discover -s tests -q); \
		fi; \
	done

test-flask:
	@if [ -x "$$HOME/.venvs/flask-csv-sql/bin/python" ]; then \
		(cd ../flask-csv-sql && "$$HOME/.venvs/flask-csv-sql/bin/python" -m unittest discover -s tests -q); \
	else \
		(cd ../flask-csv-sql && python -m unittest discover -s tests -q); \
	fi

status:
	@for d in ../*; do \
		if [ -d "$$d/.git" ]; then \
			echo "--- $${d##*/} ---"; \
			git -C "$$d" status -s; \
		fi; \
	done

# --- ds-labs (auto-added) ---
LAB_REPOS := polars-lab datasette-lab pandera-guard altair-viz mlflow-local-lab parquet-lite-lab drift-sentinel-lab sqlite-etl-runner vega-report-cli

.PHONY: status-labs test-labs
status-labs:
	@for r in $(LAB_REPOS); do \
		if [ -d "../$$r" ]; then \
			echo "--- $$r ---"; \
			git -C "../$$r" status -s; \
		fi; \
	done

test-labs:
	@for r in $(LAB_REPOS); do \
		if [ -d "../$$r/tests" ]; then \
			echo "=== ../$$r ==="; \
			if [ -x "$$HOME/.venvs/$$r/bin/python" ]; then \
				"$$HOME/.venvs/$$r/bin/python" -m unittest discover -s "../$$r/tests" -v; \
			else \
				python3 -m unittest discover -s "../$$r/tests" -v; \
			fi; \
		fi; \
	done

.PHONY: smoke-pipeline
smoke-pipeline:
	PYTHONPATH= python3 scripts/smoke_pipeline.py

.PHONY: smoke-analyst
smoke-analyst:
	PYTHONPATH= python3 scripts/smoke_analyst.py
