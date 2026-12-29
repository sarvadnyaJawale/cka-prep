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

## CoreDNS Troubleshooting

### CoreDNS Architecture
```
Pod DNS query
  → /etc/resolv.conf (nameserver 10.96.0.10)
    → kube-dns Service (ClusterIP 10.96.0.10, selector: k8s-app=kube-dns)
      → CoreDNS Pods (Deployment in kube-system, 2 replicas default)
        → Corefile (ConfigMap: coredns in kube-system)
          → kubernetes plugin: resolves cluster.local zone
          → forward plugin: external queries → /etc/resolv.conf (node's DNS)
```

### Corefile — The 3 Critical Lines
```
.:53 {
    kubernetes cluster.local in-addr.arpa ip6.arpa {  # ← Zone MUST be cluster.local
       pods insecure
       fallthrough in-addr.arpa ip6.arpa
       ttl 30
    }
    forward . /etc/resolv.conf {    # ← External DNS upstream (node's resolv.conf)
       max_concurrent 1000
    }
}
```

| Line | What it does | If wrong |
|------|-------------|----------|
| `kubernetes cluster.local` | CoreDNS resolves `*.svc.cluster.local` queries internally | Internal service DNS fails — `nslookup kubernetes.default` returns NXDOMAIN |
| `forward . /etc/resolv.conf` | External DNS queries (google.com) forwarded to node's upstream | External DNS fails — can't resolve anything outside cluster |
| `health` / `ready` | Liveness/readiness probes on `:8080` and `:8181` | CoreDNS pods restart or show NotReady |

### Exam Troubleshooting Decision Tree
```
"DNS not resolving"
  1. kubectl get pods -n kube-system -l k8s-app=kube-dns
     → Pods not running?
       → kubectl describe pod <coredns-pod> -n kube-system
       → Check events, image pull, crashloop reason
     → Pods running but DNS fails?
       → Step 2

  2. kubectl get svc kube-dns -n kube-system -o yaml
     → Check selector: must be k8s-app: kube-dns
     → Check clusterIP: should be 10.96.0.10
     → kubectl get endpoints kube-dns -n kube-system
       → Empty endpoints? Selector mismatch — fix it
       → Endpoints present? → Step 3

  3. kubectl get configmap coredns -n kube-system -o yaml
     → Check "kubernetes" zone: must be cluster.local
     → Check "forward" upstream: must be /etc/resolv.conf (or valid DNS IP)
     → Fix ConfigMap → restart: kubectl rollout restart deploy coredns -n kube-system
```

### CoreDNS Exam Speed (~90 seconds)
```bash
# 1. Check pods (5s)
kubectl get pods -n kube-system -l k8s-app=kube-dns

# 2. Check service selector + endpoints (10s)
kubectl get svc kube-dns -n kube-system -o jsonpath='{.spec.selector}'
kubectl get endpoints kube-dns -n kube-system

# 3. Check Corefile (15s)
kubectl get configmap coredns -n kube-system -o jsonpath='{.data.Corefile}'

# 4. Fix ConfigMap if needed (45s)
kubectl edit configmap coredns -n kube-system

# 5. Restart CoreDNS (5s)
kubectl rollout restart deployment coredns -n kube-system

# 6. Verify (10s)
kubectl run dns-test --rm -it --restart=Never --image=busybox -- nslookup kubernetes.default.svc.cluster.local
```

### CoreDNS Gotchas
1. **Editing ConfigMap doesn't restart pods** — CoreDNS has `reload` plugin (auto-reloads in ~30s), but `kubectl rollout restart` is faster and more reliable in exam
2. **`kube-dns` service name** — the service is called `kube-dns` (not `coredns`) for backwards compatibility
3. **Default replicas = 2** — if you see only 1 CoreDNS pod, someone scaled it down. Restore with `kubectl scale deploy coredns -n kube-system --replicas=2`
4. **Service selector mismatch** — `kube-dns` service selector must match CoreDNS pod labels (`k8s-app: kube-dns`). A wrong selector = empty endpoints = DNS blackhole
5. **`forward . /etc/resolv.conf`** — this is the node's resolv.conf mounted into the CoreDNS pod. Changing it to a bad IP (like `192.0.2.1`) breaks external DNS but NOT internal `cluster.local` resolution
6. **`kubernetes cluster.local`** — changing `cluster.local` to anything else breaks ALL internal service resolution

### CoreDNS Reference Links
- [Debugging DNS Resolution](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/) — kubernetes.io (exam-accessible)
- [Customizing DNS Service](https://kubernetes.io/docs/tasks/administer-cluster/dns-custom-nameservers/) — CoreDNS ConfigMap customization
- [CoreDNS Manual](https://coredns.io/manual/toc/) — plugin reference (not on kubernetes.io but useful for learning)

---

## Quick Decision: Which Service Type?

| Need | Use |
|------|-----|
| Pod-to-pod within cluster | **ClusterIP** (default) |
| External access via node IP | **NodePort** |
| External access via domain/path | **Ingress** + ClusterIP backend |
| Restrict pod communication | **NetworkPolicy** |
| Debug DNS resolution | `kubectl run tmp --rm -it --restart=Never --image=busybox -- nslookup <svc>.<ns>` |
