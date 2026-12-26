## 1. First-Level Troubleshooting Commands

Start with these commands whenever something goes wrong:

```bash
# Check Pods
kubectl get pods -n devops-learning

# Check Deployments
kubectl get deployments -n devops-learning

# Check Services
kubectl get services -n devops-learning

# Check recent events
kubectl get events -n devops-learning --sort-by=.lastTimestamp

# Detailed Pod information
kubectl describe pod <POD_NAME> -n devops-learning

# View Pod logs
kubectl logs <POD_NAME> -n devops-learning

# View logs from the previous container instance
kubectl logs <POD_NAME> -n devops-learning --previous
```

**Interview tip:**
- `kubectl describe` helps investigate resource details and events.
- `kubectl logs` helps identify application-level errors.

## 2. Common Kubernetes Errors

### A. Pending

**Meaning:** Kubernetes cannot find a suitable Node to schedule the Pod.

Common causes:
- Insufficient CPU or memory.
- Node selector does not match any Node.
- Untolerated Node taint.
- PVC is not bound.

Troubleshooting:

```bash
kubectl describe pod <POD_NAME> -n devops-learning
kubectl get nodes
kubectl describe nodes
kubectl get pvc -n devops-learning
```

Example event:

```text
0/1 nodes are available: insufficient memory
```

### B. ImagePullBackOff

**Meaning:** Kubernetes cannot download the container image.

Common causes:
- Incorrect image name or tag.
- Private registry authentication failure.
- Image does not exist.
- Registry connectivity issues.

Troubleshooting:

```bash
kubectl describe pod <POD_NAME> -n devops-learning
kubectl get secrets -n devops-learning
```

Check:
- Is the image path correct?
- Does the image tag exist in GHCR?
- Is the `ghcr-secret` configured correctly?
- Does the Pod reference the correct `imagePullSecrets`?

### C. CrashLoopBackOff

**Meaning:** The container starts, exits, and Kubernetes repeatedly tries to restart it.

Common causes:
- Application exception.
- Incorrect startup command.
- Missing configuration.
- Application process exits unexpectedly.

Troubleshooting:

```bash
kubectl logs <POD_NAME> -n devops-learning

kubectl logs <POD_NAME> -n devops-learning --previous

kubectl describe pod <POD_NAME> -n devops-learning
```

For our FastAPI application, check the Uvicorn startup command and application logs.

### D. OOMKilled

**Meaning:** The container exceeded its memory limit and was terminated.

Troubleshooting:

```bash
kubectl describe pod <POD_NAME> -n devops-learning

kubectl top pods -n devops-learning
```

Look for:

```text
Reason: OOMKilled
```

Possible solutions:
- Optimize application memory usage.
- Increase container memory limits if Node capacity permits.
- Investigate memory leaks.

### E. ErrImagePull

**Meaning:** The initial attempt to pull an image failed.

Unlike `ImagePullBackOff`, this is the initial failure state. Kubernetes generally retries with increasing delays, leading to `ImagePullBackOff`.

Check Pod events for the exact registry error.

### F. Failed Readiness or Liveness Probes

**Meaning:** Kubernetes health checks are failing.

- **Readiness failure:** Pod is removed from Service endpoints.
- **Liveness failure:** Container may be restarted.
- **Startup failure:** Container can be restarted if the startup probe exceeds its failure threshold.

Troubleshooting:

```bash
kubectl describe pod <POD_NAME> -n devops-learning
kubectl logs <POD_NAME> -n devops-learning
```

For our API, verify that `/health` responds successfully on port `8000`.

## 3. Service Troubleshooting

Sometimes Pods are running, but the application cannot be accessed.

Check:

```bash
kubectl get services -n devops-learning

kubectl get endpoints product-api-service -n devops-learning

kubectl get pods -n devops-learning --show-labels

kubectl describe service product-api-service -n devops-learning
```

**Common issue: Service selector mismatch**

Service selector:

```yaml
selector:
  app: product-api
```

Pod labels:

```yaml
labels:
  app: product
```

These labels do not match.

**Result:** The Service has no matching endpoints.

Remember: Service selectors must match Pod labels.

## 4. Deployment Troubleshooting

Useful commands:

```bash
# Deployment status
kubectl get deployment product-api -n devops-learning

# Detailed deployment information
kubectl describe deployment product-api -n devops-learning

# Rollout status
kubectl rollout status deployment/product-api -n devops-learning

# Rollout history
kubectl rollout history deployment/product-api -n devops-learning

# Rollback
kubectl rollout undo deployment/product-api -n devops-learning
```

If a rollout fails, inspect Pods and ReplicaSets to identify the underlying problem before rolling back.

## 5. Troubleshooting Workflow

Use this sequence when a deployment is unhealthy:

1. Run `kubectl get pods`.
2. Identify the Pod status.
3. Run `kubectl describe pod`.
4. Check Pod events.
5. Run `kubectl logs`.
6. Identify the root cause.
7. Fix the YAML, image, or application.
8. Apply the changes.
9. Verify rollout status.
10. Test the application.

## 6. Practical Troubleshooting Exercises

Try these deliberately broken configurations in your learning namespace.

| Exercise | Intentional problem | Expected symptom |
|---|---|---|
| 1 | Use a nonexistent image tag | ImagePullBackOff |
| 2 | Use an invalid nodeSelector | Pending |
| 3 | Use a mismatched Service selector | No endpoints |
| 4 | Configure an incorrect health-check path | Probe failures |
| 5 | Use an invalid application startup command | CrashLoopBackOff |

After each exercise:

1. Identify the failure.
2. Inspect events and logs.
3. Find the root cause.
4. Correct the configuration.
5. Verify recovery.

Avoid deliberately exhausting memory on your laptop. Use resource inspection and existing failure information to understand OOMKilled.

## 7. Interview Quick Reference

| Status / Issue | First command to investigate |
|---|---|
| Pending | `kubectl describe pod` |
| ImagePullBackOff | `kubectl describe pod` |
| CrashLoopBackOff | `kubectl logs --previous` |
| OOMKilled | `kubectl describe pod` |
| Probe failure | `kubectl describe pod` |
| No Service endpoints | `kubectl get endpoints` |
| Deployment rollout failure | `kubectl rollout status` |
| Node not ready | `kubectl describe node` |

## 8. Important Interview Questions

**Q1. How do you troubleshoot a Pod stuck in Pending?**

Check `kubectl describe pod`, inspect events, and verify Node resources, scheduling constraints, taints, and PVC status.

**Q2. How do you troubleshoot CrashLoopBackOff?**

Check current and previous container logs, inspect Pod events, and verify the startup command and application configuration.

**Q3. What is the difference between ErrImagePull and ImagePullBackOff?**

ErrImagePull indicates an image pull attempt failed. ImagePullBackOff indicates Kubernetes is retrying after the failure with increasing delays.

**Q4. What causes OOMKilled?**

A container exceeds its memory limit and is terminated.

**Q5. Why can a Service have no endpoints even when Pods are running?**

The Service selector may not match the Pod labels, or the matching Pods may not be Ready.

**Q6. How do you troubleshoot a failed Deployment rollout?**

Use `kubectl rollout status`, inspect the Deployment, ReplicaSets, Pods, events, and logs. Fix the root cause or roll back if necessary.

---