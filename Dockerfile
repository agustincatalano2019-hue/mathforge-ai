FROM python:3.12-slim
WORKDIR /app
COPY mathforge mathforge
COPY tests tests
RUN python -m unittest discover -s tests
ENTRYPOINT ["python","-m","mathforge.pipeline"]
