#!/bin/sh
set -eu
cd "$(dirname "$0")"

if ! command -v docker >/dev/null 2>&1; then
    printf '%s\n' 'Docker is missing. Install Docker and Compose, then rerun this command.' \
        'https://docs.docker.com/get-started/get-docker/' >&2
    exit 1
fi

if ! docker compose version --short; then
    printf '%s\n' 'Docker Compose is missing. Install the Compose plugin or update Docker Desktop.' >&2
    exit 1
fi

if ! docker info --format '{{.ServerVersion}}'; then
    printf '%s\n' 'Docker is installed but its engine is unavailable. Start Docker and check your access.' >&2
    exit 1
fi

docker compose up -d --build --wait --wait-timeout 60 web
printf '\nService: http://127.0.0.1:8080/hello\nHealth:  http://127.0.0.1:8080/healthz\n'
