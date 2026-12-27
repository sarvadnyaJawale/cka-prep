# CKA Quick Reference: Fix Broken kube-scheduler

## Symptom

```bash
kubectl run test --image=nginx
kubectl get pods
# test   0/1   Pending   0   30s

kubectl describe pod test
# Events: <none>   ← no scheduler to assign the pod
```

Pods stay Pending with zero events.

## Decision Tree

```
Pod stuck Pending, no events
  → kubectl get pods -n kube-system | grep scheduler
    → CrashLoopBackOff / not found?
      → kubectl logs kube-scheduler-cp1 -n kube-system -p
        → "kubeconfig" error   → fix --authentication-kubeconfig path
        → "port" error         → fix --secure-port value
        → "cert" error         → fix cert path in manifest
    → Running but pod still Pending?
      → Check taints/tolerations, resource limits, node affinity
```

## Key Insight: kubectl Still Works

Unlike a broken API server, a broken scheduler does NOT break kubectl.
Use `kubectl logs -p` (previous container), not `crictl`.

**Decision shortcut**: kubectl works? → `kubectl logs`. kubectl refuses? → `crictl logs`.

## Exam Speed Approach (~2 minutes)

```bash
# 1. Confirm scheduler is broken (15s)
kubectl get pods -n kube-system | grep scheduler
# CrashLoopBackOff

# 2. Read the crash reason (15s)
kubectl logs kube-scheduler-cp1 -n kube-system -p
# e.g., "unable to load kubeconfig: /etc/kubernetes/scheduler-wrong.conf"

# 3. Fix the manifest (30s)
sudo vi /etc/kubernetes/manifests/kube-scheduler.yaml
# /wrong → fix → :wq

# 4. Verify (30s)
kubectl get pods -n kube-system | grep scheduler
# Running
kubectl get pods
# Pending pod → Running
```

## Real Values from This Cluster

| Field | Value |
|-------|-------|
| Control plane node | cp1 (10.97.0.119) |
| Manifest path | `/etc/kubernetes/manifests/kube-scheduler.yaml` |
| Correct kubeconfig | `/etc/kubernetes/scheduler.conf` |
| Default secure-port | `10259` |

## Common Mistakes

1. **Using crictl when kubectl works** — API server is fine, so kubectl works.
   Save crictl for when API server is down.
2. **Using `kubectl describe` on CrashLoopBackOff** — describe shows events but
   not the crash reason. `kubectl logs -p` shows the actual error.
3. **Forgetting `-p` flag** — without `--previous`, logs shows the current
   (empty/starting) container, not the one that crashed.
4. **Not cleaning up test pods** — delete any test pods you created to verify.
