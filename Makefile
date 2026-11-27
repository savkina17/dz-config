.PHONY: install test run clean examples

install:
	pip install -r requirements.txt

test:
	python -m pytest tests/ -v

run:
	@echo "Usage: make run INPUT=file.conf OUTPUT=out.json"
	python -m src -i $(INPUT) -o $(OUTPUT)

examples:
	python -m src -i examples/physics.conf -o examples/physics.json
	python -m src -i examples/graphics.conf -o examples/graphics.json
	python -m src -i examples/finance.conf -o examples/finance.json
	@echo "Examples converted successfully."

clean:
	rm -rf __pycache__ src/__pycache__ tests/__pycache__ .pytest_cache
	rm -f examples/*.json