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
