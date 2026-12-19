.PHONY: install data run test
install:
	pip install -r requirements.txt
data:
	python -m src.generate_sample_data
run:
	python -m src.pipeline
test:
	pytest -q
