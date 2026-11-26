# Containerized Web App & Security Scan

A two-container app (Flask + Redis) packaged with Docker, deployed to Kubernetes, and scanned with Trivy in CI.

```mermaid
flowchart LR
  dev[git push] --> build[Build image]
  build --> scan[Trivy image scan]
  build --> cfg[Trivy config scan]
  scan --> k8s[kubeconform validate]
  subgraph Kubernetes
    svc[Service web :30080] --> web1[web pod]
    svc --> web2[web pod]
    web1 --> redis[(redis)]
    web2 --> redis
  end
```

## What's inside

| Path | Purpose |
| --- | --- |
| `app/` | Flask app: `/` counts visits in Redis, `/healthz` liveness, `/readyz` readiness |
| `Dockerfile` | Multi-stage build, slim base image, runs as non-root user `10001` |
| `docker-compose.yml` | Run both containers locally |
| `k8s/` | Deployments + Services with probes, resource limits and a locked-down security context |
| `.github/workflows/ci.yml` · `.gitlab-ci.yml` | Build → Trivy image + config scan → manifest validation (GitHub Actions; the GitLab CI version also pushes to the GitLab registry) |

## Run locally with Docker

```bash
docker compose up --build
curl localhost:8080          # {"message": "...", "visits": 1, ...}
docker compose down
```

## Deploy to Kubernetes (minikube / kind / KodeKloud playground)

```bash
docker build -t container-security-scan:local .
# minikube: minikube image load container-security-scan:local
# kind:     kind load docker-image container-security-scan:local

kubectl apply -f k8s/
kubectl get pods -w
curl http://<node-ip>:30080
```

## Scan the image yourself

```bash
trivy image --severity HIGH,CRITICAL container-security-scan:local
trivy config .
```

## Security choices

- **Non-root container:** `USER 10001` in the image and `runAsNonRoot` in the pod spec.
- **Least privilege at runtime:** all Linux capabilities dropped, no privilege escalation, read-only root filesystem (only `/tmp` is writable).
- **Readiness depends on Redis:** a pod only receives traffic when it can reach Redis.
- **Pipeline gate:** the build fails on CRITICAL vulnerabilities that already have a fix, while HIGH findings are still reported.

## What I learned

<!-- Write 3-4 lines in your own words: e.g. what Trivy found the first time, how you fixed it. -->
