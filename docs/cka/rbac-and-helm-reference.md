# CKA Quick Reference: RBAC & Helm

## RBAC — The 4 Objects

| Object | Scope | What it does |
|--------|-------|-------------|
| Role | Namespaced | Grants permissions within a single namespace |
| ClusterRole | Cluster-wide | Grants permissions across all namespaces or on cluster-scoped resources (nodes, PVs) |
| RoleBinding | Namespaced | Binds a Role or ClusterRole to a user/SA within one namespace |
| ClusterRoleBinding | Cluster-wide | Binds a ClusterRole to a user/SA across the entire cluster |

## RBAC Exam Speed (~30 seconds)

```bash
# 1. Create ServiceAccount (5s)
kubectl create sa deploy-bot -n app-team

# 2. Create ClusterRole (10s)
kubectl create clusterrole deployment-manager \
  --verb=create,get,list \
  --resource=deployments,statefulsets,daemonsets

# 3. Create RoleBinding (10s)
kubectl create rolebinding deploy-bot-binding \
  --clusterrole=deployment-manager \
  --serviceaccount=app-team:deploy-bot \
  -n app-team

# 4. Verify (5s)
kubectl auth can-i create deployments \
  --as=system:serviceaccount:app-team:deploy-bot -n app-team
# yes

kubectl auth can-i delete deployments \
  --as=system:serviceaccount:app-team:deploy-bot -n app-team
# no
```

## RBAC Decision Tree

```
"Grant access to X in namespace Y"
  → Need permissions in ONE namespace?
    → Use Role + RoleBinding
  → Need permissions ACROSS ALL namespaces?
    → Use ClusterRole + ClusterRoleBinding
  → Need a reusable permission set scoped per-namespace?
    → Use ClusterRole + RoleBinding (ClusterRole as template)

"Grant access to nodes/PVs/namespaces" (cluster-scoped resources)
  → Must use ClusterRole (Role can't cover cluster-scoped resources)
```

## RBAC Gotchas

1. **ClusterRole + RoleBinding** = ClusterRole scoped to that namespace (most exam questions use this pattern)
2. **`-n` is ignored for ClusterRole/ClusterRoleBinding** — they're cluster-scoped
3. **`--as=system:serviceaccount:<ns>:<name>`** — the full format for `can-i` impersonation
4. **Imperative > YAML** — `kubectl create` is 3x faster than writing YAML in the exam

---

## Helm — Core Commands

| Command | What it does |
|---------|-------------|
| `helm install <release> <chart>` | Deploy a chart as a named release |
| `helm upgrade <release> <chart>` | Update a release with new values |
| `helm rollback <release> <revision>` | Revert to a previous revision |
| `helm uninstall <release>` | Remove a release |
| `helm list` | Show installed releases |
| `helm history <release>` | Show revision history |
| `helm template <release> <chart>` | Render manifests locally (does NOT deploy) |
| `helm repo add <name> <url>` | Add a chart repository |
| `helm repo update` | Refresh repo index |
| `helm search repo <keyword>` | Find charts in added repos |

## Helm Exam Speed (~40 seconds)

```bash
# Install with custom value (15s)
kubectl create ns helm-demo
helm install web-release bitnami/nginx -n helm-demo --set replicaCount=2

# Upgrade (10s)
helm upgrade web-release bitnami/nginx -n helm-demo --set replicaCount=3

# Rollback to revision 1 (10s)
helm rollback web-release 1 -n helm-demo

# Verify (5s)
helm history web-release -n helm-demo
```

## Helm Gotchas

1. **`helm template` vs `helm install`** — template only prints YAML, doesn't deploy. Don't confuse them.
2. **`-n` is required** — Helm doesn't use kubectl's default namespace. Always specify.
3. **`--set` vs `--values`** — `--set key=value` for single overrides, `--values file.yaml` for many.
4. **Revision numbers** — start at 1 (install), increment on each upgrade. Rollback creates a new revision.
5. **Helm docs are allowed** — helm.sh/docs is accessible in the exam (not on kubernetes.io).
