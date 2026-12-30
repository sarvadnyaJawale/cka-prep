# CKA Storage & Scheduling Reference

## Storage (10% weight)

### PersistentVolume (PV) — Cluster-Level Resource
```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: data-pv          # PVs are NOT namespaced
spec:
  capacity:
    storage: 1Gi
  accessModes:
    - ReadWriteOnce       # RWO, ROX, RWX
  persistentVolumeReclaimPolicy: Retain  # Retain | Delete | Recycle(deprecated)
  storageClassName: local-storage
  hostPath:
    path: /mnt/data
```

### PersistentVolumeClaim (PVC) — Namespaced Resource
```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data-claim
  namespace: my-app
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 500Mi
  storageClassName: local-storage   # Must match PV exactly
```

### PV/PVC Binding Rules — All 3 Must Match
| Field | PV | PVC | Gotcha |
|-------|-----|-----|--------|
| storageClassName | `local-storage` | `local-storage` | Case-sensitive, must be identical |
| accessModes | `ReadWriteOnce` | `ReadWriteOnce` | PVC can't request mode PV doesn't offer |
| capacity | `1Gi` | `500Mi` | PV capacity >= PVC request (not equal) |

### Immutable Fields — Can't Edit, Must Delete + Recreate
- PV: `storageClassName`, `accessModes`, `capacity`
- PVC: `storageClassName`, `accessModes`, `resources.requests.storage`

### Mount PVC in a Pod/Deployment
```yaml
spec:
  containers:
  - name: app
    image: nginx
    volumeMounts:
    - name: data-vol
      mountPath: /usr/share/nginx/html
  volumes:
  - name: data-vol
    persistentVolumeClaim:
      claimName: data-claim    # Must match PVC name exactly
```

### StorageClass
```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast-storage
  annotations:
    storageclass.kubernetes.io/is-default-class: "true"   # Makes this the default
provisioner: rancher.io/local-path
reclaimPolicy: Delete
volumeBindingMode: WaitForFirstConsumer   # Delays binding until pod is scheduled
```

### Set/Unset Default StorageClass
```bash
# Set new default
kubectl patch storageclass fast-storage -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"true"}}}'

# Unset old default
kubectl patch storageclass old-storage -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"false"}}}'
```

### WaitForFirstConsumer vs Immediate
| Mode | When PV binds | Use case |
|------|--------------|----------|
| `Immediate` | As soon as PVC is created | Static provisioning with pre-created PVs |
| `WaitForFirstConsumer` | When a Pod using the PVC is scheduled | Dynamic provisioning, topology-aware |

PVC stays `Pending` with `WaitForFirstConsumer` until a Pod consumes it — this is **normal**, not an error.

### Exam Speed: PV + PVC + Pod (~3 minutes)
```bash
# 1. Inspect existing PV (if task says "PV exists")
kubectl get pv <name> -o yaml

# 2. Create matching PVC (match storageClassName, accessModes, capacity <=)
kubectl apply -f pvc.yaml

# 3. Verify binding
kubectl get pvc -n <ns>    # Should show Bound

# 4. Mount in pod/deployment
kubectl apply -f deploy.yaml

# 5. Verify mount works
kubectl exec <pod> -n <ns> -- ls /mount/path
```

### Troubleshooting PVC Stuck Pending
```
kubectl describe pvc <name> -n <ns>
  → "no persistent volumes available" = no PV matches (create one)
  → "storageclass not found" = storageClassName typo or missing SC
  → "waiting for first consumer" = WaitForFirstConsumer (normal, deploy a pod)
```

---

## Workloads & Scheduling (15% weight)

### Sidecar Container Pattern — Shared Volume Logging
```yaml
spec:
  containers:
  - name: app
    image: busybox
    command: ["/bin/sh", "-c", "mkdir -p /var/log/app && while true; do date >> /var/log/app/app.log; sleep 2; done"]
    volumeMounts:
    - name: log-volume
      mountPath: /var/log/app
  - name: log-shipper
    image: busybox
    command: ["/bin/sh", "-c", "tail -f /var/log/app/app.log"]
    volumeMounts:
    - name: log-volume
      mountPath: /var/log/app
  volumes:
  - name: log-volume
    emptyDir: {}           # Shared between containers, lives as long as the pod
```

### Sidecar vs Init Container
| Feature | Sidecar (regular container) | Init Container |
|---------|---------------------------|----------------|
| Runs | Alongside main container, entire pod lifetime | Before main container starts, then exits |
| Use case | Log shipping, proxy, monitoring | DB migration, config download, wait-for-service |
| In YAML | `spec.containers[]` | `spec.initContainers[]` |
| Native sidecar (v1.29+) | `spec.initContainers[]` with `restartPolicy: Always` | `spec.initContainers[]` without restartPolicy |

### Verify Sidecar
```bash
kubectl logs <pod> -c log-shipper        # Should show timestamps from app
kubectl logs <pod> -c app                # App stdout (may be empty if writing to file)
```

### Node Scheduling — nodeSelector
```yaml
spec:
  nodeSelector:
    disk: ssd             # Node must have this label
```
```bash
# Label a node
kubectl label node worker2 disk=ssd

# Verify labels
kubectl get node worker2 --show-labels
```

### Taints and Tolerations
```bash
# Taint a node (repels pods)
kubectl taint nodes worker2 env=production:NoSchedule

# Remove a taint (note the trailing -)
kubectl taint nodes worker2 env=production:NoSchedule-
```

```yaml
# Pod toleration (allows scheduling on tainted node)
spec:
  tolerations:
  - key: "env"
    operator: "Equal"      # or "Exists" (matches any value)
    value: "production"
    effect: "NoSchedule"
```

### Scheduling Evaluation Order
```
1. nodeSelector / nodeAffinity → filters nodes by labels
2. Taints / Tolerations → filters nodes by taints
3. Resource requests → filters nodes by available CPU/memory
4. Pod affinity/anti-affinity → filters by co-located pods
```
nodeSelector is evaluated FIRST. If no node matches the selector, tolerations are **never checked**.

### Node Affinity (more flexible than nodeSelector)
```yaml
spec:
  affinity:
    nodeAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        nodeSelectorTerms:
        - matchExpressions:
          - key: disk
            operator: In
            values:
            - ssd
            - nvme
```

### Troubleshooting Pending Pod — Scheduling
```bash
kubectl describe pod <name> -n <ns>
# Read Events section:
# → "didn't match Pod's node affinity/selector" = add label to node
# → "had untolerated taint" = add toleration to pod OR remove taint
# → "Insufficient cpu/memory" = reduce requests or add nodes
# → "0/N nodes are available" = check ALL reasons listed
```

### Exam Speed: Scheduling Fix (~2 minutes)
```bash
# 1. Describe the pending pod
kubectl describe pod <name> -n <ns> | grep -A5 Events

# 2. Read the EXACT error message — it tells you what to fix

# 3. Fix based on error:
# Missing label:
kubectl label node <node> key=value
# Untolerated taint:
# → Edit deployment/pod YAML to add toleration
# Wrong taint:
kubectl taint nodes <node> key-

# 4. Verify
kubectl get pods -n <ns> -o wide    # Should show Running + correct NODE
```

## Quick Reference Links
- [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) — kubernetes.io
- [Storage Classes](https://kubernetes.io/docs/concepts/storage/storage-classes/) — kubernetes.io
- [Assign Pods to Nodes](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) — kubernetes.io
- [Taints and Tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) — kubernetes.io
