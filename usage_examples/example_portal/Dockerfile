# This Dockerfile has been build with dockerize
FROM python:3.13-slim
WORKDIR /app/
RUN apt-get update
RUN apt-get install -y cmake build-essential
RUN apt-get install -y wget
RUN pip install --upgrade pip setuptools wheel
COPY . .
RUN pip install numpy
RUN pip install pandas
# Framework for running the integration
RUN pip install flask
CMD ["python","./_dockerize_host.py"]