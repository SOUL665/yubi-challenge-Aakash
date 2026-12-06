run:
	PYTHONPATH=. pytest -v && PYTHONPATH=. python -m src.main

docker-run:
	docker build -t yubi-bond-engine . && docker run --rm yubi-bond-engine