install:
	pip install -r requirements.txt

pipeline:
	python -c "from etl.extract import extract_campaign_data; from etl.transform import transform_campaign_data; from etl.load import load_campaigns; n=load_campaigns(transform_campaign_data(extract_campaign_data())); print(f'Loaded {n} records')"

api:
	uvicorn api.main:app --reload --port 8000

dashboard:
	streamlit run dashboard/app.py

test:
	pytest tests/ -v

all: install pipeline
	@echo "Setup complete. Run 'make api' or 'make dashboard' to start."
