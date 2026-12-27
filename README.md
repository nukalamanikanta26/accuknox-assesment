# Wisecow on Kubernetes

[Wisecow](https://github.com/nyrahul/wisecow) is a small web server that shows a
random quote from a cow. This repository runs it on Kubernetes with HTTPS and a
CI/CD pipeline.

```
browser --HTTPS--> Service (443) --> nginx (8443) --HTTP--> wisecow (4499)
                                     \______ same pod ______/
```

## Files

| Path | Purpose |
| --- | --- |
| `wisecow.sh` | The application (not changed) |
| `Dockerfile` | Builds the container image |
| `k8s/` | Kubernetes manifests |
| `scripts/deploy.sh` | Creates the TLS certificate and deploys the application |
| `.github/workflows/ci-cd.yaml` | CI/CD pipeline |
| `scripts/system_health.sh` | Problem 2: system health monitoring |
| `scripts/app_health_checker.py` | Problem 2: application health checker |

## Run locally

You need Linux or WSL with Docker, [kind](https://kind.sigs.k8s.io/), kubectl and openssl.

```bash
docker build -t wisecow:local .
kind create cluster --config kind-config.yaml
kind load docker-image wisecow:local
bash scripts/deploy.sh wisecow:local
curl --cacert tls.crt https://localhost:8443
```

The browser shows a warning for <https://localhost:8443> because the certificate
is self-signed. To clean up, run `kind delete cluster`.

## TLS

Wisecow only supports HTTP, so an nginx container in the same pod receives the
HTTPS traffic and forwards it to wisecow. The certificate is stored in a
Kubernetes secret, not in Git.

## CI/CD

Every push to `main`:

1. tests the Problem 2 scripts,
2. builds the image,
3. deploys it to a temporary kind cluster and checks it over HTTPS,
4. pushes the image to GitHub Container Registry,
5. deploys it to a real cluster, if one is configured.

To enable step 5, add these under *Settings > Secrets and variables > Actions*:

- secret `KUBE_CONFIG`: the output of `base64 -w0 ~/.kube/config`
- variable `DEPLOY_ENABLED`: `true`

The cluster must be reachable from the internet, and the image must be public.

## Problem 2 scripts

```bash
bash scripts/system_health.sh
python3 scripts/app_health_checker.py https://example.com
```

The first script needs Linux. It checks CPU, memory, disk and processes, and saves
alerts to `system_health.log`. The second one needs Python 3.10 or newer.

## Known limitation

Wisecow handles one request at a time, so several requests at the same moment
can get a `502` error from nginx.
