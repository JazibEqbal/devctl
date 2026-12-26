# Helm – Kubernetes Package Manager

## 1. What is Helm?

**Helm is a package manager for Kubernetes.** It helps us package, configure, install, upgrade, and roll back Kubernetes applications.

Helm simplifies Kubernetes application management by allowing us to define reusable application templates and manage environment-specific configurations.

Think of Helm as **APT/YUM for Linux or npm for Node.js**, but for Kubernetes applications.

## 2. Why Do We Need Helm?

Imagine deploying the same FastAPI application into three environments:

| Environment | Replicas | Configuration      |
|-------------|---------:|--------------------|
| Development |        1 | Minimal resources  |
| Testing     |        2 | Moderate resources |
| Production  |        4 | Higher resources   |

### Without Helm
- Maintain separate Kubernetes YAML files for each environment.
- Duplicate Deployment, Service, ConfigMap, and other manifests.
- Updating configurations requires modifying multiple files.
- Maintaining consistency across environments becomes difficult.

### With Helm
- Maintain a single reusable Helm chart.
- Use separate values files for each environment.
- Override configurations without duplicating Kubernetes manifests.
- Easily install, upgrade, and roll back application releases.

## 3. Helm Chart Structure

A **Helm Chart** is a collection of files that describe a Kubernetes application.

| File / Directory         | Purpose                                                |
|--------------------------|--------------------------------------------------------|
| `Chart.yaml`             | Chart name, version, application version, and metadata |
| `values.yaml`            | Default configuration values                           |
| `values-dev.yaml`        | Development-specific configuration                     |
| `values-test.yaml`       | Testing-specific configuration                         |
| `values-prod.yaml`       | Production-specific configuration                      |
| `templates/`             | Kubernetes resource templates                          |
| `templates/_helpers.tpl` | Reusable template helper definitions                   |
| `charts/`                | Downloaded chart dependencies                          |
| `templates/NOTES.txt`    | Instructions displayed after installation              |
| `.helmignore`            | Files to exclude when packaging the chart              |

### Important Chart.yaml Fields

```yaml
apiVersion: v2
name: product-api
description: Helm chart for FastAPI application
type: application
version: 0.1.0
appVersion: "1.0.0"
```

- `apiVersion`: Helm chart API version. Helm 3 charts generally use `v2`.
- `name`: Chart name.
- `version`: Helm chart version.
- `appVersion`: Version of the application being deployed.
- `type`: Chart type (`application` or `library`).

**Important:** `version` and `appVersion` are different. Updating application code does not necessarily require changing the chart's structure, but the relevant image tag or application version should be updated.

## 4. Helm Core Concepts

| Concept      | Description                                                          |
|--------------|----------------------------------------------------------------------|
| Chart        | A package containing Kubernetes resource templates and configuration |
| Release      | An installed instance of a Helm chart                                |
| Repository   | A location where Helm charts are stored and distributed              |
| Values       | Configuration parameters used to customize a chart                   |
| Templates    | Dynamic Kubernetes YAML files rendered by Helm                       |
| Revision     | A version of a release created during installation or upgrades       |
| Dependencies | Other charts required by a parent chart                              |
| Hooks        | Actions executed at specific points in the Helm lifecycle            |
| Rollback     | Restoring a release to an earlier revision                           |

### Chart vs Release

- **Chart:** The application package.
- **Release:** A deployed instance of that chart.

For example, the same `product-api` chart can be installed as:

```bash
helm install product-api-dev ./helm/product-api -n dev
helm install product-api-prod ./helm/product-api -n prod
```

These are two separate releases of the same chart.

## 5. Values and Configuration Management

Helm uses `values.yaml` to define default configuration.

Example:

**values.yaml**

```yaml
replicaCount: 1

image:
  repository: myregistry/product-api
  tag: latest
  pullPolicy: IfNotPresent

service:
  type: ClusterIP
  port: 8000
```

**values-prod.yaml**

```yaml
replicaCount: 4

image:
  tag: "1.2.0"

service:
  type: ClusterIP
  port: 8000
```

Inside `templates/deployment.yaml`, we reference values using Helm template syntax:

```yaml
spec:
  replicas: {{ .Values.replicaCount }}
```

### Values Precedence

Helm applies values in the following order, from lowest to highest precedence:

1. Chart's default `values.yaml`.
2. Values supplied through the first `-f` file.
3. Additional values files supplied later with `-f`.
4. Command-line overrides supplied with `--set`.

Example:

```bash
helm upgrade --install product-api-dev ./helm/product-api \
  --namespace devops-learning \
  --create-namespace \
  -f ./helm/product-api/values-dev.yaml \
  --set replicaCount=2
```

Here, `replicaCount=2` takes precedence over the value defined in `values-dev.yaml`.

**Note:** `--set` is not the only command-line override option. Helm also supports `--set-string`, `--set-file`, and `--set-json`.

## 6. Helm Template Functions and Objects

Helm uses Go templates along with the Sprig function library.

Some important template concepts:

| Syntax               | Purpose                                |
|----------------------|----------------------------------------|
| `.Values`            | Access configuration values            |
| `.Release.Name`      | Access release name                    |
| `.Release.Namespace` | Access release namespace               |
| `.Chart.Name`        | Access chart name                      |
| `.Chart.Version`     | Access chart version                   |
| `.Capabilities`      | Access Kubernetes and API capabilities |
| `include`            | Include a named helper template        |
| `required`           | Require a value to be provided         |
| `default`            | Provide a default value                |
| `quote`              | Wrap a value in quotes                 |
| `toYaml`             | Convert an object into YAML            |
| `nindent`            | Add indentation and a newline          |
| `if / else`          | Conditional rendering                  |
| `range`              | Iterate over collections               |
| `with`               | Change the current template context    |

Example:

```yaml
metadata:
  name: {{ include "product-api.fullname" . }}
  labels:
    app: {{ .Chart.Name | quote }}
```

`_helpers.tpl` is commonly used to define reusable naming conventions and labels.

## 7. Essential Helm Commands

### A. Chart Development and Validation

| Command                                        | Purpose                                 |
|------------------------------------------------|-----------------------------------------|
| `helm create product-api`                      | Create a starter chart                  |
| `helm lint ./helm/product-api`                 | Check chart structure and common issues |
| `helm show chart ./helm/product-api`           | Display chart metadata                  |
| `helm show values ./helm/product-api`          | Display default values                  |
| `helm template product-api ./helm/product-api` | Render Kubernetes manifests locally     |
| `helm package ./helm/product-api`              | Package chart into a `.tgz` archive     |

### B. Installation and Deployment

**Install a Helm chart:**

```bash
helm install product-api ./helm/product-api \
  --namespace devops-learning \
  --create-namespace
```

**Install or upgrade a release:**

```bash
helm upgrade --install product-api ./helm/product-api \
  --namespace devops-learning \
  --create-namespace \
  -f ./helm/product-api/values-dev.yaml
```

`upgrade --install` is commonly used in CI/CD pipelines because it installs the release if it does not exist or upgrades it if it already exists.

### C. Rendering and Debugging

**Render all templates:**

```bash
helm template product-api ./helm/product-api \
  --namespace devops-learning
```

**Render a specific template:**

```bash
helm template product-api ./helm/product-api \
  --namespace devops-learning \
  --show-only templates/deployment.yaml
```

**Debug installation without deploying:**

```bash
helm install product-api ./helm/product-api \
  --namespace devops-learning \
  --dry-run \
  --debug
```

### D. Release Management

| Command                                             | Purpose                                     |
|-----------------------------------------------------|---------------------------------------------|
| `helm list`                                         | List releases in the current namespace      |
| `helm list -A`                                      | List releases across all namespaces         |
| `helm status product-api -n devops-learning`        | Show release status                         |
| `helm history product-api -n devops-learning`       | Show release revision history               |
| `helm get values product-api -n devops-learning`    | Display release values                      |
| `helm get values product-api -n devops-learning -a` | Display computed values, including defaults |
| `helm get manifest product-api -n devops-learning`  | Display generated Kubernetes manifests      |
| `helm get notes product-api -n devops-learning`     | Display release notes                       |
| `helm uninstall product-api -n devops-learning`     | Uninstall a release                         |

### E. Upgrade and Rollback

**Upgrade a release:**

```bash
helm upgrade product-api ./helm/product-api \
  -n devops-learning \
  -f ./helm/product-api/values-prod.yaml
```

**View release history:**

```bash
helm history product-api -n devops-learning
```

**Rollback to a previous revision:**

```bash
helm rollback product-api 1 -n devops-learning
```

Here, `1` represents the target revision number.

### F. Dependency Management

| Command | Purpose |
|---|---|
| `helm dependency update ./helm/product-api` | Download and update chart dependencies |
| `helm dependency list ./helm/product-api` | List chart dependencies |
| `helm dependency build ./helm/product-api` | Build dependencies from the lock file |

Dependencies are declared in `Chart.yaml`.

### G. Helm Repository Management

| Command                                                    | Purpose                                  |
|------------------------------------------------------------|------------------------------------------|
| `helm repo add bitnami https://charts.bitnami.com/bitnami` | Add a chart repository                   |
| `helm repo update`                                         | Refresh repository indexes               |
| `helm repo list`                                           | List configured repositories             |
| `helm search repo nginx`                                   | Search charts in configured repositories |
| `helm search hub nginx`                                    | Search charts on Artifact Hub            |

## 8. Helm Validation and Testing

Different commands validate different aspects of a Helm deployment.

| Command                          | What It Validates                                     |
|----------------------------------|-------------------------------------------------------|
| `helm lint`                      | Chart structure and common chart issues               |
| `helm template`                  | Renders templates into Kubernetes YAML                |
| `kubectl --dry-run=server`       | Validates resources against the Kubernetes API server |
| `helm install --dry-run --debug` | Simulates installation and displays rendered output   |
| `helm test`                      | Executes tests defined in the installed chart         |

### Example validation workflow

**Step 1: Lint the chart**

```bash
helm lint ./helm/product-api
```

**Step 2: Render templates**

```bash
helm template product-api ./helm/product-api \
  -n devops-learning \
  -f ./helm/product-api/values-dev.yaml
```

**Step 3: Validate against the Kubernetes API server**

```bash
helm template product-api ./helm/product-api \
  -n devops-learning \
  -f ./helm/product-api/values-dev.yaml |
kubectl apply --dry-run=server -f -
```

**Step 4: Install or upgrade**

```bash
helm upgrade --install product-api ./helm/product-api \
  -n devops-learning \
  --create-namespace \
  -f ./helm/product-api/values-dev.yaml
```

**Step 5: Execute Helm tests**

```bash
helm test product-api -n devops-learning
```

Note: `helm test` runs Kubernetes resources defined as Helm test hooks, typically Jobs. It does not automatically test every Kubernetes resource.

## 9. Important Advanced Helm Concepts

### A. Helm Hooks

Helm hooks allow us to execute Kubernetes resources at specific points in the release lifecycle.

Common hooks:

- `pre-install`
- `post-install`
- `pre-upgrade`
- `post-upgrade`
- `pre-delete`
- `post-delete`
- `test`

Example:

```yaml
metadata:
  annotations:
    "helm.sh/hook": post-install
```

Hooks are useful for database migrations, initialization tasks, and post-deployment validation.

### B. Helm Chart Dependencies

A chart can depend on other charts.

Example:

```yaml
dependencies:
  - name: redis
    version: "20.x.x"
    repository: https://charts.bitnami.com/bitnami
```

Download dependencies using:

```bash
helm dependency update ./helm/product-api
```

### C. Helm Rollback

Helm maintains release revision history.

For example:

```text
Revision 1 -> Initial deployment
Revision 2 -> Application upgrade
Revision 3 -> Configuration change
```

If revision 3 causes problems, we can roll back:

```bash
helm rollback product-api 2 -n devops-learning
```

Rollback creates another release revision that restores the previous release configuration.

**Important:** Helm rollback does not automatically reverse external side effects such as database migrations or changes made outside Helm.

### D. Helm Secrets

Avoid storing plaintext credentials directly in `values.yaml` or committing them to Git.

Common approaches include:

- Kubernetes Secrets.
- External Secrets Operator.
- Secrets managers such as AWS Secrets Manager or HashiCorp Vault.
- Encrypted values files using tools such as SOPS.

Remember that Kubernetes Secrets are not automatically encrypted in etcd unless encryption at rest is configured.

### E. Helm and Kubernetes

Helm does not replace Kubernetes.

- Kubernetes manages containers, workloads, networking, and cluster resources.
- Helm manages the packaging, configuration, installation, upgrades, and lifecycle of Kubernetes applications.

Helm generates Kubernetes manifests and interacts with the Kubernetes API to manage releases.

---

## 10. Quick Revision – Important Differences

| Comparison                          | Difference                                                              |
|-------------------------------------|-------------------------------------------------------------------------|
| Chart vs Release                    | Chart is a package; Release is an installed instance                    |
| `version` vs `appVersion`           | Chart version vs application version                                    |
| `helm lint` vs `helm template`      | Checks chart issues vs renders Kubernetes manifests                     |
| `helm install` vs `helm upgrade`    | Installs a new release vs upgrades an existing release                  |
| `helm upgrade --install`            | Installs if absent, upgrades if present                                 |
| `helm rollback` vs `helm uninstall` | Restores an earlier revision vs removes a release                       |
| `values.yaml` vs `templates/`       | Configuration data vs Kubernetes resource templates                     |
| Helm vs kubectl                     | Application package management vs direct Kubernetes resource management |

## 11. Typical Helm Deployment Workflow

```text
Create Helm Chart
       |
       v
Configure values.yaml
       |
       v
Create Kubernetes Templates
       |
       v
Configure Environment-Specific Values
       |
       v
helm lint
       |
       v
helm template
       |
       v
Server-Side Dry Run
       |
       v
helm upgrade --install
       |
       v
Verify Deployment
       |
       v
helm test
       |
       v
Monitor Release
       |
       v
Rollback if Required
```

**Key Takeaway:** Helm makes Kubernetes deployments reusable, configurable, versioned, and easier to manage across multiple environments.