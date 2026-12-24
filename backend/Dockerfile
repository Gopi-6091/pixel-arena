FROM alpine:3.24 AS runtime
RUN apk upgrade --no-cache && apk add --no-cache python3 libffi libstdc++ sqlite-libs
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

FROM runtime AS build
RUN apk add --no-cache py3-pip && python3 -m venv --without-pip /opt/venv
COPY requirements.txt .
RUN pip --python /opt/venv install --no-cache-dir --only-binary=:all: -r requirements.txt \
    && pip --python /opt/venv check

FROM runtime
ENV PATH="/opt/venv/bin:$PATH"
COPY --from=build /opt/venv /opt/venv
WORKDIR /srv
RUN mkdir /data && chown 10001:10001 /data
COPY alembic.ini .
COPY app/*.py app/
COPY migrations/env.py migrations/
COPY migrations/versions/*.py migrations/versions/
USER 10001:10001
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --no-access-log"]
