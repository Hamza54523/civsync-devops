# CivSync — DevOps Phase 2 (MVP)

CivSync is a civic issue reporting application for citizens, department officers and administrators. It provides user registration, verification, login, password recovery, reporting and administration of departments, categories and service areas.

## 1. Submission links

- **GitHub:** https://github.com/Hamza54523/civsync-devops
- **Live application:** https://reply-shelter-tux.ngrok-free.dev
- **CI/CD:** https://github.com/Hamza54523/civsync-devops/actions
- **Grafana dashboard:** [Exported JSON](monitoring/civsync-dashboard.json)
- **Architecture diagram:** [High-resolution PNG](docs/DEVOPS_ARCHITECTURE.png)
- **Demo video:** Add the link to the actual 3–5 minute unedited recording before submission.

The public HTTPS demo runs on Minikube through ngrok. The host, Kubernetes cluster and tunnel must remain online for external access. Grafana remains private; the JSON file and live dashboard screenshots are the submission evidence.

## 2. Architecture

![CivSync DevOps architecture](docs/DEVOPS_ARCHITECTURE.png)

GitHub Actions tests, builds and scans the application, then pushes images to GHCR. Its CD job dispatches a private deployment workflow that updates the Kubernetes backend and frontend images. PostgreSQL and media use persistent storage. Prometheus collects metrics; Alloy collects application container logs and sends them to Loki. Grafana displays both.

## 3. Required DevOps implementation

| Requirement | Implementation |
|---|---|
| GitHub | Public repository, feature branches, protected main and reviewed PRs (#2 and #3). Sensitive values use secrets. |
| Docker | Multi-stage backend/frontend Dockerfiles, non-root runtime, Docker Compose, GHCR tags (latest, short and full commit SHA). |
| Kubernetes | Minikube deployments, services, readiness/liveness probes, ConfigMaps, Secrets and persistent volumes. Public gateway exposes the app through HTTPS. |
| Automated CI | Code linting, unit tests, Docker image builds, Trivy scans and publication on main. |
| Automated CD | A private Windows self-hosted runner updates the Kubernetes images after successful main CI and watches rollouts. |
| Observability | Prometheus, Grafana, Loki and Alloy. Dashboard shows HTTP requests, P95/P99 latency, 5xx error rate, CPU, memory and live logs. |
| Alerting | HighHTTPErrorRate: HTTP 5xx ratio above 5% for 2 minutes. Promtool rule tests passed. |

All deployment and monitoring components use free local/open-source or free-tier services.

## 4. Setup instructions

### Docker Compose

```powershell
git clone https://github.com/Hamza54523/civsync-devops.git civsync
cd civsync
Copy-Item .env.docker.example .env.docker
Copy-Item .env.smtp.example .env.smtp
# Fill private values in the copied files.
docker compose up --build -d
docker compose exec backend python manage.py seed_demo_config
docker compose exec backend python manage.py createsuperuser
```

Open http://localhost:8080. Never commit real credentials.

### Kubernetes (new local cluster)

```powershell
minikube start --driver=docker --cpus=2 --memory=3072
docker build -t civsync-backend:v1.0.0 ./backend
docker build -t civsync-frontend:v1.0.0 ./frontend
minikube image load civsync-backend:v1.0.0
minikube image load civsync-frontend:v1.0.0
kubectl create namespace civsync
kubectl create secret generic civsync-secrets -n civsync --from-env-file=.env.docker
kubectl create secret generic civsync-email -n civsync --from-env-file=.env.smtp
kubectl apply -n civsync -f k8s/configmap.yaml
kubectl apply -n civsync -f k8s/postgres.yaml
kubectl rollout status deployment/db -n civsync --timeout=180s
kubectl apply -n civsync -f k8s/backend.yaml
kubectl apply -n civsync -f k8s/frontend.yaml
kubectl get pods,svc,pvc -n civsync
kubectl exec -it -n civsync deployment/backend -c backend -- python manage.py seed_demo_config
kubectl exec -it -n civsync deployment/backend -c backend -- python manage.py createsuperuser
kubectl port-forward -n civsync svc/frontend 8080:8080
```

Match image tags and secret keys with the manifests. On an existing cluster, reuse the namespace and database. Seed demo configuration and create a demo administrator using the existing Django management commands; never publish passwords. Local debug settings must not be exposed publicly.

### Monitoring

For a new cluster, create the Grafana administrator secret locally, then apply the manifests:

```powershell
$secure = Read-Host "Grafana admin password" -AsSecureString
$plain = [PSCredential]::new("admin", $secure).GetNetworkCredential().Password
kubectl create secret generic grafana-admin -n civsync --from-literal="password=$plain"
Remove-Variable secure,plain
kubectl apply -n civsync -f monitoring/prometheus.yaml
kubectl apply -n civsync -f monitoring/loki.yaml
kubectl apply -n civsync -f monitoring/alloy.yaml
kubectl apply -n civsync -f monitoring/grafana.yaml
kubectl get pods -n civsync
```

Open Prometheus and Grafana via port-forward in separate terminals:

```powershell
kubectl port-forward -n civsync svc/prometheus 9090:9090
kubectl port-forward -n civsync svc/grafana 3000:3000
```

Import the provided dashboard JSON. The verified Grafana recovery uses a 10-minute startup probe and 1 CPU/768 MiB limit; persist this in the Grafana manifest before recreating it. For the existing public demo, keep the public-gateway port-forward (18080:8080) and ngrok agent running.

## 5. API documentation

Main API routes, checked against the original CivSync source URL definitions. All restricted actions require the appropriate authenticated role; state-changing session requests require CSRF protection.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health/` | Backend and database health |
| GET | `/api/auth/csrf/`, `/api/auth/me/` | CSRF token and current user |
| POST | `/api/auth/register/` | Citizen registration |
| POST | `/api/auth/verify-email/`, `/api/auth/verify-email/resend/` | Verify or resend email code |
| POST | `/api/auth/login/`, `/api/auth/logout/` | Sign in/out |
| POST | `/api/auth/password-change/`, `/api/auth/password-reset/`, `/api/auth/password-reset/confirm/` | Account password management |
| GET | `/api/catalog/categories/`, `/api/catalog/service-areas/`, `/api/catalog/departments/` | Read configuration |
| GET | `/api/catalog/categories/{category_id}/departments/` | Responsible departments |
| GET, POST | `/api/admin/officers/`, `/api/admin/departments/`, `/api/admin/categories/`, `/api/admin/subcategories/`, `/api/admin/service-areas/`, `/api/admin/rules/` | Admin-only configuration/management; detail paths support GET, PUT and PATCH as implemented; rules also support DELETE |
| POST | `/api/reports/` | Submit report |
| GET | `/api/reports/mine/`, `/api/reports/{report_id}/`, `/api/reports/{report_id}/photos/{photo_id}/` | Authorized access to reports and photos |
| GET | `/metrics` (private backend) | Prometheus HTTP counters and latency |

Routing is defined in [backend/config/urls.py](backend/config/urls.py) and the module API URL files. The original application architecture and requirement mapping are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/TRACEABILITY.md](docs/TRACEABILITY.md). Verify route definitions against the current branch before submitting.

## 6. Live CI/CD verification

- Original version: **App Version: v1.0.0**
- Updated version: **App Version: v1.0.1 - Live Change Verified**
- PR #3 merged into main: **6d34c04**
- Both live deployments used the full merge commit SHA as their GHCR image tag.
- Public application displayed the updated version after the automated rollout.
- Latest observed cluster check: **8/8 pods Ready**, including Grafana after startup recovery.

Earlier local tests passed (119 backend tests); the monitoring PR CI also passed. Prometheus alert unit tests passed. The application health check returned HTTP 200 on most polling attempts, with two recorded failures; uninterrupted availability was not established. Capture final main workflow success and current full dashboard screenshots for submission; save tested Grafana startup and resource settings in its manifest. No independent uptime guarantee is claimed.

## 7. Team contributions

| Student name | SAP ID | GitHub |
|---|---|---|
| Malik Hamza Shahid | 54523 | [Hamza54523](https://github.com/Hamza54523) |
| Jaffar Nawaz | 56474 | [56474-MJN](https://github.com/56474-MJN) |
| Ziafat Hussain | 55062 | [Ziafat-Hussain](https://github.com/Ziafat-Hussain) |

All three members worked together on the CivSync project, collaborating on implementation, testing, deployment and verification. The repository's commit history and pull requests record the individual changes and reviews.

## 8. Demo recording (3–5 minutes)

Show the MVP running, the code version change through a reviewed PR, CI/CD stages, the updated public application and live Prometheus/Grafana/Loki metrics. Record the real system without editing, and add the video URL in section 1.
