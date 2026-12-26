# GitOps & Argo CD

## 1. What is GitOps?

GitOps is a deployment approach where **Git acts as the single source of truth** for the desired state of infrastructure and applications.

Instead of manually deploying Kubernetes resources, we store deployment configurations (YAML manifests, Helm charts, Kustomize files, etc.) in a Git repository.

### How it works

1. Developers update deployment configurations in Git.
2. A GitOps tool detects the changes.
3. The tool compares the desired state in Git with the live state in Kubernetes.
4. It synchronizes the cluster to match the desired state.

## 2. What is Argo CD?

Argo CD is a **declarative GitOps Continuous Delivery (CD) tool for Kubernetes**.

It continuously monitors a Git repository and compares two states:

- **Desired State:** Configuration defined in Git.
- **Live State:** Resources currently running in the Kubernetes cluster.

If both states differ, Argo CD marks the application as `OutOfSync` and can synchronize the cluster with the desired state.

## 3. Important Argo CD Terminologies

| Term           | Description                                           |
|----------------|-------------------------------------------------------|
| Application    | Represents an application managed by Argo CD.         |
| Repository     | Git source containing deployment configurations.      |
| Sync           | Applies the desired configuration to Kubernetes.      |
| Manual Sync    | User manually initiates synchronization.              |
| Automated Sync | Automatically synchronizes Git changes.               |
| Self-Heal      | Corrects manual changes made directly to the cluster. |
| Prune          | Deletes resources removed from Git.                   |
| Healthy        | Application resources are functioning as expected.    |
| Synced         | Live state matches the desired state in Git.          |
| OutOfSync      | Live state differs from the desired state.            |
| Revision       | Specific Git commit or version being deployed.        |

**Important:**

- Automated Sync: Deploys changes detected in Git.
- Self-Heal: Reverts unwanted manual cluster changes.
- Prune: Removes resources that no longer exist in Git (when enabled).

## 4. Argo CD Application States

Argo CD primarily reports two important application statuses.

### Sync Status

| Status    | Meaning                                   |
|-----------|-------------------------------------------|
| Synced    | Git and cluster configurations match.     |
| OutOfSync | Git and cluster configurations differ.    |
| Unknown   | Argo CD cannot determine the sync status. |

### Health Status

| Status      | Meaning                                        |
|-------------|------------------------------------------------|
| Healthy     | Resources are functioning normally.            |
| Progressing | Resources are still being deployed or updated. |
| Degraded    | One or more resources are unhealthy.           |
| Suspended   | Resource execution is suspended.               |
| Missing     | Expected resource is missing.                  |
| Unknown     | Health status cannot be determined.            |

## 5. Common Argo CD Commands

### Using kubectl

```bash
# List Argo CD applications
kubectl get applications -n argocd

# Get detailed application information
kubectl describe application <application_name> -n argocd

# Delete an Argo CD Application resource
kubectl delete application <application_name> -n argocd
```

### Using Argo CD CLI

```bash
# Inspect application
argocd app get <application_name>

# Compare Git and live cluster configurations
argocd app diff <application_name>

# Synchronize application manually
argocd app sync <application_name>

# View application history
argocd app history <application_name>

# Roll back to a previous deployment
argocd app rollback <application_name> <revision>

# Delete application
argocd app delete <application_name> --yes
```

**Note:** Deleting an Argo CD Application may also delete its managed Kubernetes resources, depending on its deletion/finalizer configuration. Understand the impact before deleting it.

## 6. Common Argo CD Issues

| Problem                      | Possible Reason                                       |
|------------------------------|-------------------------------------------------------|
| OutOfSync                    | Git and cluster configurations differ.                |
| ComparisonError              | Invalid manifest or rendering issue.                  |
| SyncFailed                   | Deployment, validation, or permission failure.        |
| Degraded                     | One or more resources are unhealthy.                  |
| Repository connection failed | Invalid repository URL or credentials.                |
| ImagePullBackOff             | Image unavailable or registry authentication failure. |
| Missing                      | Expected Kubernetes resource does not exist.          |
| Progressing                  | Resource deployment has not completed.                |

## 7. Troubleshooting Commands

| Command                                                           | Purpose                                                    |
|-------------------------------------------------------------------|------------------------------------------------------------|
| `argocd app get <application_name>`                                      | Inspect application status.                                |
| `argocd app diff <application_name>`                                     | Compare desired and live states.                           |
| `argocd app logs <application_name>`                                     | View application logs, where supported by the CLI version. |
| `kubectl describe application <application_name> -n argocd`              | Inspect application conditions and events.                 |
| `kubectl get pods -n argocd`                                      | Check Argo CD components.                                  |
| `kubectl logs -n argocd deployment/argocd-application-controller` | Inspect application controller logs.                       |
| `kubectl get events -n argocd --sort-by=.lastTimestamp`           | Check recent namespace events.                             |

## 8. Important Points to Remember

- Git is the **single source of truth** in GitOps.
- Argo CD follows a pull-based deployment model: it monitors Git and reconciles the cluster.
- Argo CD continuously compares desired and live states.
- `OutOfSync` does not always mean deployment failure; it simply means the states differ.
- Automated Sync does not automatically enable Self-Heal or Prune.
- Self-Heal and Prune must be configured separately.
- Argo CD supports Helm, Kustomize, plain Kubernetes YAML, and other configuration management tools.

## 9. Summary

Argo CD is a Kubernetes GitOps continuous delivery tool that continuously monitors Git repositories and compares the desired state with the live state of a Kubernetes cluster. It helps maintain consistency through synchronization, automated deployment, self-healing, and pruning.