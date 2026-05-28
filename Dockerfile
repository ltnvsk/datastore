FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY config.py .
COPY elt1_stg.py .
COPY elt2_dds.py .

CMD ["python", "-c", "from elt1_stg import main; main(); from elt2_dds import main; main()"]
