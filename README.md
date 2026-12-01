# Laptop HTTP service

Clone or download this repo, then open a terminal in its folder. The launcher checks for Docker and Compose, points you to installation if needed, then waits for the service and prints both URLs.

| Platform | Start command |
| --- | --- |
| Windows (PowerShell) | `powershell -NoProfile -ExecutionPolicy Bypass -File .\start.ps1` |
| macOS or Linux | `sh ./start.sh` |
| Docker Compose directly | `docker compose up -d --build --wait` |

The first build downloads a public Python image. The service needs no account or card. Open [the greeting](http://127.0.0.1:8080/hello) or [the health endpoint](http://127.0.0.1:8080/healthz). A healthy service returns `{"status": "ok"}` and appears as `healthy` in `docker compose ps`.

Run `python -m unittest -v` for the two HTTP tests. Use `docker compose down` to stop.

## Check crash recovery

With the service up and healthy for at least 10 seconds, deliberately kill its Python process from inside the disposable container:

```sh
docker compose exec -T web python -c "import os, signal; pid = int(open('/proc/1/task/1/children').read().split()[0]); os.kill(pid, signal.SIGKILL)"
```

Docker may disconnect the command as the container exits. Within a few seconds, `docker compose ps` should show `healthy` again and `/hello` should answer. `docker compose logs --tail=30 web` shows a `GET /healthz` again once the replacement process is serving.

## Troubleshooting

If `/healthz` fails, run `docker compose ps -a` and `docker compose logs --tail=50 web`. Docker restarts the container when the process exits. If health checks fail while the process stays up, save the logs, run `docker compose restart web`, and check `/healthz` again. I’d alert if three consecutive external health checks fail, because a hung process can stay running while users get no response.

## Optional public demo

```sh
docker compose --profile demo up -d --build --wait
docker compose logs -f demo
```

Copy the printed `https://…trycloudflare.com` URL and append `/hello` or `/healthz`. The service runs on your laptop and Cloudflare forwards public requests to it. A [Quick Tunnel](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/) needs no account or card. The address changes on tunnel restart and works while the laptop, tunnel, and service stay online. The repository is the durable submission link. Run `docker compose --profile demo down` to take the demo offline.

## Optional kind rollout

With Docker, [kind](https://kind.sigs.k8s.io/docs/user/quick-start/), `kubectl`, and Python installed, run these commands in the repository folder:

```sh
kind create cluster --name laptop-http --config kind-cluster.yaml
docker build -t laptop-http-service:local .
kind load docker-image laptop-http-service:local --name laptop-http
kubectl --context kind-laptop-http apply -f kind-service.yaml
kubectl --context kind-laptop-http rollout status deployment/laptop-http --timeout=90s
python check_rollout.py
```

The check sends requests through the local Service at `http://127.0.0.1:18080/hello` while updating the greeting. It requires seeing the greeting change and fails if any sampled request times out, errors, or returns an unexpected response. The Deployment runs two replicas, starts a healthy replacement before taking an old replica down, and gives traffic a few seconds to move before stopping the old process. Clean up with `kind delete cluster --name laptop-http`.

## One thing I’d change

I’d add a request deadline to keep a slow client from tying up a connection indefinitely.
