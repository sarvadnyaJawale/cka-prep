# CKA Quick Reference: Troubleshoot Pod Failures

## Master Decision Tree

```
Pod not running
  → kubectl describe pod <name> → check Events section
    → "Failed to pull image"         → ImagePullBackOff (fix image name)
    → "Back-off restarting"          → CrashLoopBackOff (fix command/config)
    → "Insufficient memory/cpu"      → Pending (fix resource requests)
    → "node(s) had taint"            → Pending (add toleration or remove taint)
    → <no events at all>             → Scheduler is down (see troubleshoot-broken-scheduler.md)
```

## CrashLoopBackOff — Wrong Command or Config

### Symptom
```bash
kubectl get pods
# crash-app   0/1   CrashLoopBackOff   5 (30s ago)   2m
```

### Exam Speed Fix (~1 min)
```bash
# 1. Check what the container is doing (15s)
kubectl logs crash-app --previous
# e.g., "exec: sleep-invalid: not found"

# 2. Delete and recreate with correct command (30s)
kubectl delete pod crash-app --force
kubectl run crash-app --image=busybox --command -- sleep 3600

# 3. Verify (15s)
kubectl get pods crash-app
# Running
```

### Key Point
`kubectl logs --previous` shows the crashed container's output — the error
tells you exactly what went wrong. Don't guess from `describe` alone.

---

## ImagePullBackOff — Wrong Image Name

### Symptom
```bash
kubectl get pods
# web-app   0/1   ImagePullBackOff   0   30s
```

### Exam Speed Fix (~1 min)
```bash
# 1. Read the events (15s)
kubectl describe pod web-app | grep -A5 Events
# "Failed to pull image ngnix:latest"
# Spot the typo: ngnix → nginx

# 2. Delete and recreate (30s)
kubectl delete pod web-app --force
kubectl run web-app --image=nginx --restart=Never

# 3. Verify (15s)
kubectl get pods web-app
# Running
```

### Common Typos in Exam
- `ngnix` → `nginx`
- `buxybox` → `busybox`
- `reddis` → `redis`
- Wrong tag: `nginx:lates` → `nginx:latest`
- Private registry without imagePullSecrets

---

## Pending Pod — Resource Over-request

### Symptom
```bash
kubectl get pods
# memory-hog   0/1   Pending   0   30s

kubectl describe pod memory-hog | grep -A5 Events
# "0/3 nodes are available: 3 Insufficient memory"
```

### Exam Speed Fix (~1 min)
```bash
# 1. See what it's requesting (15s)
kubectl describe pod memory-hog | grep -A3 Requests
# memory: 64Gi  ← way too much

# 2. Check what nodes actually have (optional, 10s)
kubectl describe nodes | grep -A5 "Allocatable:" | grep memory

# 3. Delete and recreate with reasonable request (30s)
kubectl delete pod memory-hog --force
kubectl run memory-hog --image=nginx --restart=Never \
  --overrides='{"spec":{"containers":[{"name":"memory-hog","image":"nginx","resources":{"requests":{"memory":"64Mi"}}}]}}'

# 4. Verify (15s)
kubectl get pods memory-hog
# Running
```

### Key Point
`Gi` vs `Mi` — a single letter difference. Always double-check units.

---

## Pending Pod — Taint + No Toleration

### Symptom
```bash
kubectl get pods
# taint-test   0/1   Pending   0   30s

kubectl describe pod taint-test | grep -A5 Events
# "0/3 nodes are available: 1 node(s) had untolerated taint {special: true}"
```

### Two Valid Fixes

**Option A: Add toleration to pod** (when question says "fix the pod")
```bash
kubectl delete pod taint-test --force
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: Pod
metadata:
  name: taint-test
spec:
  nodeSelector:
    kubernetes.io/hostname: worker1
  tolerations:
  - key: "special"
    operator: "Equal"
    value: "true"
    effect: "NoSchedule"
  containers:
  - name: taint-test
    image: nginx
EOF
```

**Option B: Remove taint from node** (when question says "make the pod run")
```bash
kubectl taint nodes worker1 special=true:NoSchedule-
# The trailing - removes the taint. Pod schedules immediately.
```

### Key Point
Read the question carefully — "fix the pod" means add toleration.
"Ensure the pod runs" allows either approach. Option B is faster (~5 seconds).

---

## General Pod Troubleshooting Rules

1. **Always start with `kubectl describe pod`** — the Events section has the answer 90% of the time
2. **`kubectl logs --previous`** for CrashLoopBackOff — shows why it crashed
3. **Delete + recreate** is faster than `kubectl edit` for pods (pods are immutable for most fields)
4. **Check units** — `Gi` vs `Mi`, `m` (millicores) vs whole cores
5. **Clean up test pods** — delete any pods you created for testing
