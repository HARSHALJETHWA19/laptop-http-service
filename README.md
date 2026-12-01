# Laptop HTTP service

Start Docker with Compose, then run this from the repository root:

```sh
docker compose up -d --build --wait
```

`docker compose ps` should show `web` as `healthy`. Open `http://127.0.0.1:8080/healthz` for `{"status": "ok"}` and `http://127.0.0.1:8080/hello` for a JSON greeting. The first build downloads the public Python base image. The service runs on your laptop and listens on its loopback address.

Run the two HTTP tests with `python -m unittest -v`. Use `docker compose down` to stop and remove the container.

## If it stops responding

Run `docker compose ps -a` and `docker compose logs --tail=50 web`. Docker restarts the container if the service process exits. If the process stays alive but health checks fail, capture the logs, run `docker compose restart web`, and check `/healthz` again.

## One thing I’d change

I’d add a request deadline to keep a slow client from tying up a connection indefinitely.
