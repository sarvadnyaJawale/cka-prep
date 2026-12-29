# CKA Quick Reference: Kustomize & CRDs

## Kustomize — Base + Overlay Pattern

### Base Directory Structure
```
app/
├── base/
│   ├── kustomization.yaml    # lists its own resources
│   ├── deployment.yaml
│   └── service.yaml
└── overlays/
    └── production/
        └── kustomization.yaml  # references ../../base (the DIRECTORY)
```

### Base kustomization.yaml
```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
- deployment.yaml
- service.yaml
```

### Overlay kustomization.yaml — Memorize This Structure
```yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
- ../../base              # DIRECTORY, not individual files
namespace: production
namePrefix: prod-
images:
- name: nginx
  newTag: "1.27"
patches:
- target:
    kind: Deployment
    name: web-app
  patch: |-
    - op: replace
      path: /spec/replicas
      value: 3
```

### Exam Speed (~30 seconds)
```bash
# Create overlay directory
mkdir -p overlays/production

# Write kustomization.yaml (use heredoc)
cat <<EOF > overlays/production/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
- ../../base
namespace: production
namePrefix: prod-
EOF

# Apply
kubectl create ns production
kubectl apply -k overlays/production/

# Verify
kubectl get deploy,svc -n production
```

### Kustomize Gotchas
1. **`resources` points to a DIRECTORY** — the base directory that has its own `kustomization.yaml`, NOT individual YAML files
2. **Error: "file is not in or below"** — you referenced a file path instead of a directory
3. **`kubectl apply -k`** — the `-k` flag, not `-f`
4. **`kubectl kustomize <dir>`** — preview rendered YAML without applying (like `helm template`)
5. **Patches use JSON Patch format** — `op: replace`, `path: /spec/replicas`, `value: 3`

### Kustomize Reference Links
- [Kustomize overview](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/) — kubernetes.io (exam-accessible)
- [Kustomize built-in transformers](https://kubectl.docs.kubernetes.io/references/kustomize/builtins/) — namePrefix, nameSuffix, images, patches
- [Kustomize examples](https://github.com/kubernetes-sigs/kustomize/tree/master/examples) — official GitHub examples

---

## CRDs — Custom Resource Definitions

### Key Difference: Built-in vs Custom Resources
| | Built-in Resources | Custom Resources (CRDs) |
|--|-------------------|----------------------|
| Create | `kubectl create deploy ...` (imperative) | **YAML only** — no imperative command |
| Discover fields | `kubectl explain deployment.spec` | `kubectl explain <kind>.spec` (same) |
| Short names | Built-in (`deploy`, `svc`, `po`) | Defined in CRD spec (`shortNames`) |
| API group | `apps/v1`, `v1` | Custom (`stable.example.com/v1`) |

### Exam Speed (~45 seconds)
```bash
# 1. List all CRDs (5s)
kubectl get crd

# 2. Discover apiVersion and fields (10s)
kubectl explain backup
kubectl explain backup.spec

# 3. Create CR with heredoc (30s)
cat <<EOF | kubectl apply -f -
apiVersion: stable.example.com/v1
kind: Backup
metadata:
  name: db-nightly
spec:
  schedule: "0 2 * * *"
  retentionDays: 7
  target: postgres-main
EOF

# 4. Verify (5s)
kubectl get bk db-nightly -o yaml
```

### CRD Exam Workflow
```
"A CRD exists, create an instance of it"
  1. kubectl get crd              → find the CRD name
  2. kubectl explain <kind>       → get apiVersion + group
  3. kubectl explain <kind>.spec  → get required fields
  4. Write YAML + kubectl apply   → create the CR
  5. kubectl get <kind>           → verify
```

### CRD Gotchas
1. **No imperative `kubectl create`** — CRDs always need YAML
2. **`kubectl explain` works** — it reads the CRD's OpenAPI schema, use it to discover fields
3. **`apiVersion` = `<group>/<version>`** — from the CRD's `spec.group` + `spec.versions[].name`
4. **Short names** — defined in CRD's `spec.names.shortNames` (e.g., `bk` for Backup)
5. **Namespaced vs Cluster-scoped** — check CRD's `spec.scope` field
6. **Required fields** — `kubectl explain` shows which fields are required

### CRD Reference Links
- [Custom Resources](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) — kubernetes.io (exam-accessible)
- [CustomResourceDefinition API](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/) — creating and using CRDs
- [kubectl explain](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_explain/) — discovering any resource's schema

---

## Quick Decision: Which Tool When?

| Scenario | Tool |
|----------|------|
| Same app, different configs per environment | **Kustomize** (base + overlays) |
| Install third-party packaged app | **Helm** (chart from repo) |
| Existing CRD, create an instance | **YAML + kubectl apply** |
| Discover unknown resource fields | **kubectl explain** (works for all types) |
