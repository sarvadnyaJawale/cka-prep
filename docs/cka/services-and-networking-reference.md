# CKA Quick Reference: Services & Networking

## Service Types

| Type | Scope | Use Case |
|------|-------|----------|
| ClusterIP | Internal only | Default — pod-to-pod communication within cluster |
| NodePort | External via node IP:port | Expose service on every node's IP at a static port (30000-32767) |
| LoadBalancer | External via cloud LB | Cloud provider provisions external load balancer |
| ExternalName | DNS alias | Maps service to external DNS name (CNAME) |

## Expose a Deployment — Exam Speed (~15 seconds)

```bash
# ClusterIP (default)
kubectl expose deploy web-frontend --name=web-frontend-svc --port=80 -n <ns>

# NodePort
kubectl expose deploy web-frontend --name=web-frontend-nodeport --port=80 --type=NodePort -n <ns>

# Patch specific nodePort (if question requires exact port)
kubectl patch svc web-frontend-nodeport -n <ns> \
  -p '{"spec":{"ports":[{"port":80,"nodePort":30080}]}}'
```

### Service Verification
```bash
kubectl get svc -n <ns>
kubectl get endpoints <svc-name> -n <ns>    # must show pod IPs

# In-cluster test (ClusterIP)
kubectl run tmp --rm -it --restart=Never --image=busybox -- wget -qO- --timeout=3 <svc-name>.<ns>

# External test (NodePort)
curl http://<node-ip>:<nodePort>
```

### Service Gotchas
1. **Always use `--restart=Never`** for test pods — without it, `kubectl run` creates a Deployment which takes longer to attach and can timeout
2. **Empty endpoints** = selector doesn't match pod labels — check with `kubectl get endpoints`
3. **`kubectl expose`** reads the deployment's pod template labels automatically — fastest way

---

## Kubernetes DNS Resolution

When a pod starts, kubelet injects `/etc/resolv.conf`:
```
nameserver 10.96.0.10          # CoreDNS ClusterIP
search <pod-ns>.svc.cluster.local svc.cluster.local cluster.local
```

### DNS Name Formats
| Format | When to Use |
|--------|-------------|
| `<svc-name>` | Same namespace only |
| `<svc-name>.<namespace>` | Cross-namespace (most common in exam) |
| `<svc-name>.<namespace>.svc.cluster.local` | Full FQDN (always works) |

### DNS Gotcha
- **Same namespace**: `wget api-server` works
- **Cross namespace**: `wget api-server.backend-ns` required — bare name won't resolve
- **Exam questions often test cross-namespace access** — always use `<svc>.<ns>` format

---

## NetworkPolicy

### Default Behavior
- **No NetworkPolicy** = all traffic allowed (ingress + egress)
- **Any NetworkPolicy selecting a pod** = default deny for that direction, only explicitly allowed traffic passes

### Exam Pattern: Allow Ingress from Specific Namespace

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-frontend-only
  namespace: backend-ns          # applied IN the target namespace
spec:
  podSelector: {}                # all pods in backend-ns
  policyTypes:
  - Ingress                      # ONLY Ingress, not Egress (see gotcha #1)
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          purpose: frontend      # source namespace must have this label
    ports:
    - port: 80
      protocol: TCP
```

### NetworkPolicy Exam Speed (~60 seconds)
```bash
# 1. Check namespace labels (5s)
kubectl get ns frontend-ns --show-labels

# 2. Write + apply NetworkPolicy YAML (45s)
cat <<EOF | kubectl apply -f -
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-frontend-only
  namespace: backend-ns
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          purpose: frontend
    ports:
    - port: 80
EOF

# 3. Verify — test allowed + denied (10s)
kubectl run t1 --rm -it --restart=Never --image=busybox -n frontend-ns -- wget -qO- --timeout=3 api-server.backend-ns
kubectl run t2 --rm -it --restart=Never --image=busybox -n default -- wget -qO- --timeout=3 api-server.backend-ns
```

### NetworkPolicy Gotchas
1. **Don't add `Egress` to policyTypes unless asked** — adding it blocks all outbound from target pods including DNS resolution
2. **`podSelector: {}`** = all pods in the namespace (not an empty selector that matches nothing)
3. **`namespaceSelector` vs `podSelector`** — `namespaceSelector` filters source namespace, `podSelector` under `from` filters source pods
4. **AND vs OR** — two entries under `from:` = OR. Two selectors in same entry = AND:
   ```yaml
   # OR: from namespace A OR from pods with label B
   - from:
     - namespaceSelector: {matchLabels: {env: prod}}
     - podSelector: {matchLabels: {role: frontend}}

   # AND: from pods with label B in namespace A
   - from:
     - namespaceSelector: {matchLabels: {env: prod}}
       podSelector: {matchLabels: {role: frontend}}
   ```
5. **Namespace labels** — `kubernetes.io/metadata.name=<ns-name>` exists by default on all namespaces since K8s 1.22+

### NetworkPolicy Reference Links
- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/) — kubernetes.io (exam-accessible)
- [Declare Network Policy](https://kubernetes.io/docs/tasks/administer-cluster/declare-network-policy/) — step-by-step walkthrough

---

## Ingress

### Imperative Command — Exam Speed (~10 seconds)
```bash
kubectl create ingress web-ingress \
  --class=nginx \
  --rule="myapp.example.com/app=app-svc:80" \
  --rule="myapp.example.com/api=api-svc:80" \
  -n <ns>
```
Default pathType is `Prefix`. **Much faster than writing YAML.**

### YAML Format (when you need more control)
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web-ingress
  namespace: ingress-drill
spec:
  ingressClassName: nginx
  rules:
  - host: myapp.example.com
    http:
      paths:
      - path: /app
        pathType: Prefix
        backend:
          service:
            name: app-svc
            port:
              number: 80
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: api-svc
            port:
              number: 80
```

### Ingress Verification
```bash
kubectl get ingress -n <ns>
kubectl describe ingress web-ingress -n <ns>   # check backends show endpoints
```

### Ingress Gotchas
1. **`pathType` is required** — choose `Prefix` (matches path and sub-paths) or `Exact` (exact match only)
2. **`ingressClassName`** not `annotations` — since K8s 1.19+, use `spec.ingressClassName` field
3. **Imperative `kubectl create ingress`** exists and is faster than YAML — use `--rule` flag
4. **IngressClass must exist** — check with `kubectl get ingressclass` before creating Ingress

### Ingress Reference Links
- [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) — kubernetes.io (exam-accessible)
- [Ingress Controllers](https://kubernetes.io/docs/concepts/services-networking/ingress-controllers/) — list of supported controllers

---

## Quick Decision: Which Service Type?

| Need | Use |
|------|-----|
| Pod-to-pod within cluster | **ClusterIP** (default) |
| External access via node IP | **NodePort** |
| External access via domain/path | **Ingress** + ClusterIP backend |
| Restrict pod communication | **NetworkPolicy** |
| Debug DNS resolution | `kubectl run tmp --rm -it --restart=Never --image=busybox -- nslookup <svc>.<ns>` |
