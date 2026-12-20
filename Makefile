.PHONY: test status

test:
	@for d in ../csv-dedup-key ../data-manifest-sha ../md-report-builder ../csv-diff-guard ../json-schema-gate ../flask-csv-sql; do \
		if [ -d "$$d/tests" ]; then \
			echo "=== $$d ==="; \
			(cd "$$d" && python -m unittest discover -s tests -q); \
		fi; \
	done

status:
	@for d in ../*; do \
		if [ -d "$$d/.git" ]; then \
			echo "--- $${d##*/} ---"; \
			git -C "$$d" status -s; \
		fi; \
	done
