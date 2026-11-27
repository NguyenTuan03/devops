FROM python:3.9-slim

# set working dir
WORKDIR /backend

COPY . /backend/

RUN pip install flask

EXPOSE 5000

CMD ["python", "main.py"]