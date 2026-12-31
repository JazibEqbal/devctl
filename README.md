# Project DEVCTL (Devops + Kubectl)

A hands-on, end-to-end DevOps project built around a simple FastAPI
application. The project demonstrates source control, CI,
containerization, image security, Kubernetes, Helm, GitOps, monitoring,
and centralized logging.

> **Project goal:** Build practical DevOps skills and an interview-ready
> portfolio using free tools and a local Kubernetes environment. No paid
> cloud infrastructure is required.

------------------------------------------------------------------------

## Table of Contents

-   [Technology Stack](#technology-stack)
-   [Architecture and Workflow](#architecture-and-workflow)
-   [Project Structure](#project-structure)
-   [Prerequisites](#prerequisites)
-   [Application Overview](#application-overview)
-   [Local Setup](#local-setup)
-   [Docker Setup](#docker-setup)
-   [GitHub Actions CI and GHCR](#github-actions-ci-and-ghcr)
-   [Kubernetes Setup](#kubernetes-setup)
-   [Helm Deployment](#helm-deployment)
-   [Argo CD GitOps](#argo-cd-gitops)
-   [Prometheus and Grafana](#prometheus-and-grafana)
-   [Useful Commands](#useful-commands)
-   [Important Project Decisions](#important-project-decisions)
-   [Security Notes](#security-notes)
-   [Current Status and Next Steps](#current-status-and-next-steps)

------------------------------------------------------------------------

## Technology Stack

  -----------------------------------------------------------------------
  Area                    Technology              Purpose
  ----------------------- ----------------------- -----------------------
  Version control         Git, GitHub             Source control and
                                                  collaboration

  Application             Python, FastAPI         Sample REST API

  Testing                 Pytest, HTTPX           Automated API tests

  CI/CD                   GitHub Actions          Test, build, scan and
                                                  publish workflow

  Containerization        Docker, Docker Compose  Build and run
                                                  containers

  Image registry          GitHub Container        Store container images
                          Registry (GHCR)         

  Image security          Trivy                   Scan container images
                                                  for vulnerabilities

  Orchestration           Kubernetes              Deploy and manage
                                                  application workloads

  Local cluster           Minikube                Run Kubernetes locally

  Package management      Helm                    Template and manage
                                                  Kubernetes resources

  GitOps                  Argo CD                 Reconcile Kubernetes
                                                  with Git

  Metrics                 Prometheus              Collect and query
                                                  metrics

  Dashboards              Grafana                 Visualize metrics and
                                                  logs

  Logging                 Grafana Loki, Grafana   Planned centralized log
                          Alloy                   aggregation and
                                                  collection
  -----------------------------------------------------------------------

The project is designed for a Linux laptop with approximately 16 GB RAM.
Run only the components needed for the current exercise rather than
starting every service together.

------------------------------------------------------------------------

## Architecture and Workflow

### Architecture design

```text
                         DEVELOPER
                             |
                             v
                          GITHUB
                             |
                             v
                  +----------------------+
                  |   GITHUB ACTIONS     |
                  |----------------------|
                  | 1. Run Pytest        |
                  | 2. Build Docker Image|
                  | 3. Trivy Scan        |
                  | 4. Publish Image     |
                  +----------------------+
                             |
                             v
                    +------------------+
                    |       GHCR       |
                    +------------------+
                             |
                   Update image SHA in Git
                             |
                             v
                    +------------------+
                    |   GITHUB REPO    |
                    |   Helm Charts    |
                    +------------------+
                             |
                             v
                    +------------------+
                    |     ARGO CD      |
                    |      GitOps      |
                    +------------------+
                             |
                             v
              +--------------------------------+
              |       MINIKUBE / KUBERNETES    |
              |                                |
              |  +--------------------------+  |
              |  |    PRODUCT API           |  |
              |  |    FastAPI               |  |
              |  +--------------------------+  |
              |              |                 |
              |       +------+-------+         |
              |       |              |         |
              |       v              v         |
              |   METRICS          LOGS        |
              |       |              |         |
              |       v              v         |
              |  +----------+   +----------+   |
              |  |Prometheus|   |  Alloy   |   |
              |  +----------+   +----------+   |
              |       |              |         |
              |       v              v         |
              |  +----------+   +----------+   |
              |  |Alertmgr  |   |   Loki   |   |
              |  +----------+   +----------+   |
              |                      |         |
              +----------------------+---------+
                             |
                             v
                    +------------------+
                    |      GRAFANA     |
                    |------------------|
                    | Metrics Dashboard|
                    | Log Exploration  |
                    +------------------+

```

### CI workflow

1.  Developer pushes code or opens a pull request.
2.  GitHub Actions checks out the repository.
3.  Python dependencies are installed and Pytest tests run.
4.  Docker image is built after tests pass.
5.  Trivy scans the image for HIGH and CRITICAL vulnerabilities.
6.  On a push to `main`, the image is published to GHCR.
7.  The workflow updates the Helm image tag in Git to the commit SHA.
8.  Argo CD detects the Git change and reconciles the Kubernetes
    deployment.

### Runtime monitoring workflow

-   FastAPI exposes application metrics at `/metrics`.
-   Prometheus scrapes the application metrics endpoint.
-   Grafana queries Prometheus and displays dashboards.
-   Loki and Alloy will provide centralized log collection and querying
    in the next phase.

### Important deployment boundary

GitHub-hosted runners cannot directly access a Minikube cluster running
on a developer's laptop. This project uses GitHub Actions for CI and
image publishing, while Argo CD running inside the local cluster handles
deployment from Git. Do not expose the local Minikube API publicly for
this learning project.

------------------------------------------------------------------------

## Project Structure

The tree below describes the repository layout established or planned
through the current learning stages. Some directories are reserved for
later Terraform, Ansible, and logging exercises.

``` text
devctl/
├── .github/
│   └── workflows/
│       └── ci.yml
├── application/
│   ├── __init__.py
│   ├── app.py
│   ├── requirements.txt
│   ├── tests/
│   │   ├── __init__.py
│   │   └── test_app.py
├── docker/
│   ├── Dockerfile
├── helm/
│   └── product-api-app/
│       ├── Chart.yaml
│       ├── values.yaml
│       ├── values-dev.yaml
│       ├── values-staging.yaml
│       ├── values-prod.yaml
│       └── templates/
├── kubernetes/
│   ├── deployment.yml
│   ├── service.yml
│   ├── ingress.yml
│   ├── hpa.yml
│   ├── pvc.yml
│   ├── secret.yml
│   ├── configmap.yml
│   ├── role-binding.yml
│   ├── network-policy.yml
│   ├── service-account.yml
│   ├── namespace.yml
│   ├── role.yml
│   └── argocd-application.yaml
├── monitoring/
│   ├── prometheus-values.yaml
│   ├── grafana-values.yaml
│   ├── loki-values.yaml
│   ├── alloy-values.yaml
├── docs/
├── compose.yaml
├── .dockerignore
├── .gitignore
└── README.md
```

The Helm `templates/` directory contains the chart templates for
resources such as Deployment, Service, ConfigMap, Secret, HPA and
Ingress. Keep the actual repository tree in sync as you add or rename
files. The Grafana dashboard JSON and ConfigMap are the provisioning
artifacts created in the Grafana exercise.

------------------------------------------------------------------------

## Prerequisites

Install the following on a Linux machine:

-   Git
-   Python 3.12 and `venv`
-   Docker Engine and Docker Compose plugin
-   `kubectl`
-   Minikube
-   Helm
-   GitHub account and a GitHub repository

Argo CD CLI is optional; the Argo CD UI can be used for the main
learning workflow.

Check installations:

``` bash
git --version
python3 --version
docker --version
docker compose version
kubectl version --client
minikube version
helm version
```

### Start Minikube

This project uses Docker as the Minikube driver:

``` bash
minikube start --driver=docker --cpus=4 --memory=4096 --disk-size=25g
kubectl get nodes
```

The resource allocation is a starting point, not a requirement for
running every add-on simultaneously. Adjust based on available laptop
resources.

------------------------------------------------------------------------

## Application Overview

The sample service is **DevOps Product API**, built with FastAPI. It
uses a small in-memory product list to keep the application simple and
focus learning on DevOps.

### API endpoints

| Method | Endpoint                     | Purpose                 |
| ------ | ---------------------------- | ----------------------- |
| GET    | `/`                          | Application information |
| GET    | `/health`                    | Health check            |
| GET    | `/api/info`                  | API metadata            |
| GET    | `/api/products`              | List products           |
| GET    | `/api/products/{product_id}` | Get a product           |
| POST   | `/api/products`              | Add a product           |
| GET    | `/metrics`                   | Prometheus metrics      |

Interactive API documentation is available at `/docs`.

**Note:** Product data is held in memory. It resets when the application
restarts and is not shared between replicas. This is intentional for the
learning project; it is not a production persistence design.

### Dependencies

`application/requirements.txt`:

``` text
fastapi
uvicorn[standard]
prometheus-client
```

------------------------------------------------------------------------

## Local Setup

Clone your repository and enter the project directory:

``` bash
git clone https://github.com/JazibEqbal/devctl.git
cd devctl
```

Create and activate a virtual environment:

``` bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

``` bash
python -m pip install --upgrade pip
pip install -r application/requirements.txt
```

Run tests:

``` bash
pytest application/tests/ -v
```

Run the API locally:

``` bash
uvicorn application.app:app --host 0.0.0.0 --port 8000 --reload
```

Open:

-   API: `http://localhost:8000`
-   Swagger UI: `http://localhost:8000/docs`
-   Metrics: `http://localhost:8000/metrics`

Stop the local server with `Ctrl+C`.

------------------------------------------------------------------------

## Docker Setup

Build and run the API using Docker Compose:

``` bash
docker compose up -d --build
docker compose ps
docker compose logs -f
```

Check the container health:

``` bash
docker inspect --format='{{.State.Health.Status}}' product-api-compose
```

Stop the application:

``` bash
docker compose down
```

Build the image directly:

``` bash
docker build -f docker/Dockerfile -t product-api:local .
```

------------------------------------------------------------------------

## GitHub Actions CI and GHCR

The workflow is located at:

``` text
.github/workflows/ci.yml
```

It runs tests, builds the Docker image, scans it with Trivy, and
publishes the image to GHCR on pushes to `main`.

### Image naming

The workflow uses the lowercased GitHub repository name:

``` text
ghcr.io/OWNER/REPOSITORY:TAG
```

**Important:** GHCR image paths must be lowercase. The workflow converts
`GITHUB_REPOSITORY` to lowercase before tagging the image.

### Image tags

-   Commit SHA: immutable reference for a specific build.
-   `latest`: convenient moving reference for learning and local
    testing.

The GitOps image update uses the commit SHA so that the deployment
points to a specific image version.

### GitHub Actions permissions

The workflow needs:

-   `contents: read` to check out source code.
-   `packages: write` to publish images.
-   `contents: write` for the image-update commit to the repository.

Keep permissions scoped to the job that needs them. The workflow uses
`GITHUB_TOKEN`; do not hardcode a personal access token in YAML.

### Private GHCR package

If the package is private, Kubernetes needs credentials to pull it.
Create a GitHub token with the minimum required package-read permission
and create a Kubernetes image pull secret. Never commit the token.

------------------------------------------------------------------------

## Kubernetes Setup

The local cluster is Minikube. The application namespace is:

``` text
devctl
```

Create it if needed:

``` bash
kubectl create namespace devctl
```

Apply standalone Kubernetes manifests when using the non-Helm learning
deployment:

``` bash
kubectl apply -f kubernetes/deployment.yml
kubectl apply -f kubernetes/service.yml
```

Inspect resources:

``` bash
kubectl get all -n devctl
kubectl get pods -n devctl -o wide
kubectl describe deployment product-api -n devctl
kubectl logs -n devctl deployment/product-api
```

The Kubernetes learning exercises cover:

-   Namespace, Deployment and Service
-   ConfigMaps and Secrets
-   Readiness, liveness and startup probes
-   Requests, limits and HPA
-   Rolling updates and rollbacks
-   Networking and NetworkPolicies
-   PersistentVolumes and PersistentVolumeClaims
-   Ingress
-   RBAC
-   Node selection, affinity, taints and tolerations
-   Troubleshooting common Pod and Service failures

Some features, such as NetworkPolicy enforcement, depend on the
cluster's network plugin and configuration.

------------------------------------------------------------------------

## Helm Deployment

The chart is stored at:

``` text
helm/product-api-app/
```

Validate and render it:

``` bash
helm lint helm/product-api-app
helm template product-api helm/product-api-app \
  --namespace devctl
```

Install the chart:

``` bash
helm install product-api helm/product-api-app \
  --namespace devctl \
  --create-namespace
```

Inspect the release:

``` bash
helm status product-api -n devctl
helm list -n devctl
```

For a normal Helm-managed environment, use `helm upgrade` to apply chart
changes:

``` bash
helm upgrade product-api helm/product-api-app \
  --namespace devctl
```

The chart includes configurable image, service, resources, application
configuration, Secret, autoscaling and Ingress settings.
Environment-specific values files are used to demonstrate configuration
differences.

**GitOps ownership rule:** Once Argo CD manages this Helm release, make
deployment changes in Git and let Argo CD reconcile them. Avoid
independent Helm upgrades or rollbacks that create drift from the Git
source of truth.

------------------------------------------------------------------------

## Argo CD GitOps

Argo CD runs inside the local Kubernetes cluster and watches the Git
repository for the Helm chart.

The Application manifest is:

``` text
kubernetes/argocd-application.yaml
```

Update the repository URL and other placeholders before applying it:

``` bash
kubectl apply -f kubernetes/argocd-application.yaml
```

Check Argo CD resources:

``` bash
kubectl get pods -n argocd
kubectl get applications -n argocd
```

Useful Argo CD concepts:

-   **Sync:** Applies the desired state from Git.
-   **Automated sync:** Applies detected Git changes automatically.
-   **Self-heal:** Reverts live changes that differ from Git.
-   **Prune:** Deletes managed resources removed from Git.
-   **Synced:** Live state matches the desired Git state.
-   **Healthy:** Resources pass Argo CD health checks.

The sample Application configuration uses automated sync and self-heal.
Pruning is disabled in the initial learning configuration to reduce the
risk of accidental resource deletion.

The CI workflow updates the Helm image tag in Git after publishing the
image. Argo CD then detects the new desired state and deploys it.

------------------------------------------------------------------------

## Prometheus and Grafana

### Prometheus

Prometheus is installed using the community Helm chart and the
configuration file:

``` text
monitoring/prometheus-values.yaml
```

Add the Helm repository and install:

``` bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

helm install prometheus prometheus-community/prometheus \
  --namespace devctl \
  -f monitoring/prometheus-values.yaml
```

Port-forward the Prometheus service:

``` bash
kubectl port-forward -n devctl svc/prometheus-server 9090:80
```

Open `http://localhost:9090`.

Useful PromQL examples:

``` promql
up
up{job="product-api"}
rate(app_requests_total[5m])
sum by (http_status) (app_requests_total)
```

The application exposes metrics at `/metrics` using `prometheus-client`.
Prometheus is configured to scrape the Product API service.

### Alerting

Prometheus alert rules define conditions such as application
unavailability, high latency and elevated HTTP error rates. Prometheus
evaluates the rules; Alertmanager handles grouping, routing, silencing
and notifications.

### Grafana

Grafana is installed using the Grafana Helm chart and:

``` text
monitoring/grafana-values.yaml
```

Install:

``` bash
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update

helm install grafana grafana/grafana \
  --namespace devctl \
  -f monitoring/grafana-values.yaml
```

Port-forward:

``` bash
kubectl port-forward -n devctl svc/grafana 3000:80
```

Open `http://localhost:3000`.

The sample learning configuration uses `admin` / `admin123` as temporary
credentials. Change these before any non-learning use; do not expose
this Grafana instance publicly.

Add Prometheus as a Grafana data source using the in-cluster URL:

``` text
http://prometheus-server.devctl.svc.cluster.local
```

The dashboard exercise covers request count, request rate, HTTP errors,
average latency, API availability and response distribution.

Dashboard provisioning files:

``` text
monitoring/product-api-dashboard.json
monitoring/grafana-dashboard-configmap.yaml
```

The dashboard sidecar watches labelled ConfigMaps and loads dashboard
JSON into Grafana. Keep the JSON and ConfigMap manifest in Git so
dashboard changes can be reviewed and version-controlled.

------------------------------------------------------------------------

## Useful Commands

### Minikube

``` bash
minikube status
minikube dashboard
minikube stop
minikube start --driver=docker --cpus=4 --memory=4096 --disk-size=25g
```

### Kubernetes

``` bash
kubectl get pods -A
kubectl get all -n devctl
kubectl describe pod POD_NAME -n devctl
kubectl logs POD_NAME -n devctl
kubectl logs -f deployment/product-api -n devctl
kubectl get events -n devctl --sort-by=.metadata.creationTimestamp
kubectl rollout status deployment/product-api -n devctl
kubectl rollout history deployment/product-api -n devctl
```

### Helm

``` bash
helm list -A
helm status RELEASE_NAME -n devctl
helm history RELEASE_NAME -n devctl
helm get values RELEASE_NAME -n devctl
helm template RELEASE_NAME CHART_PATH -n devctl
```

### Docker

``` bash
docker ps
docker images
docker logs CONTAINER_NAME
docker inspect CONTAINER_NAME
docker compose ps
docker compose logs -f
```

### Git

``` bash
git status
git add .
git commit -m "describe the change"
git push
git pull --rebase
```

------------------------------------------------------------------------

## Important Project Decisions

1.  **Free-first:** Use local tools and GitHub's free capabilities where
    available. Service limits and free-tier policies can change.
2.  **Local Kubernetes:** Minikube runs on the Linux laptop; no paid
    cloud cluster is required.
3.  **GitOps deployment:** Argo CD watches Git and deploys the Helm
    chart. Git is the source of truth for application deployment
    configuration.
4.  **Immutable image tag:** The commit SHA is used for deployment
    traceability.
5.  **Simple application:** The API uses hardcoded in-memory data. The
    focus is DevOps, not database or business-logic complexity.
6.  **Resource-aware learning:** A 16 GB machine may not comfortably run
    every monitoring and Kubernetes component at once. Start only the
    services needed for the current exercise.
7.  **No public Minikube exposure:** Use local port-forwarding for
    access to dashboards and services.

------------------------------------------------------------------------

## Security Notes

-   Never commit passwords, API keys, GitHub tokens or kubeconfig files.
-   Use Kubernetes Secrets for learning, but remember that a Secret is
    not automatically encrypted at rest in every cluster configuration.
-   Do not use the sample Grafana password outside a disposable local
    environment.
-   Keep GitHub Actions permissions minimal.
-   Review Trivy findings; the current workflow is configured to fail on
    HIGH and CRITICAL findings that have fixes available.
-   Use least-privilege access for Argo CD repository credentials and
    Kubernetes RBAC.
-   Do not expose the Minikube API server or internal dashboards to the
    public internet.

------------------------------------------------------------------------

## License

@jazibeqbal2026
