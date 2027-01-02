# CKA Cluster Architecture Domain Drill — Reference (25% Weight)

## Drill Summary

| Q# | Sub-topic | Task | Key Command | Result |
|----|-----------|------|-------------|--------|
| Q1 | RBAC | SA + Role + RoleBinding in namespace | `kubectl create sa/role/rolebinding` | PASS |
| Q2 | RBAC | ClusterRole + ClusterRoleBinding | `kubectl create clusterrole/clusterrolebinding` | PASS |
| Q3 | RBAC | Fix broken RBAC — RoleBinding in wrong ns | `kubectl get rolebindings -A` | PASS |
| Q4 | Node Ops | Drain worker node | `kubectl drain --ignore-daemonsets --force` | PASS |
| Q5 | Node Ops | Cordon node + verify scheduling | `kubectl cordon/uncordon` | PASS |
| Q6 | Node Ops | Label node + nodeSelector scheduling | `kubectl label node` + YAML nodeSelector | PASS |
| Q7 | kubeadm | CP upgrade procedure (dry run) | `kubeadm upgrade plan/apply` | PASS |
| Q7b | kubeadm | Real CP upgrade 1.31.13→1.31.14 | Full upgrade sequence | PASS |
| Q8 | kubeadm | Worker upgrade procedure | `kubeadm upgrade node` (not apply!) | PASS (3 attempts) |
| Q9 | etcd | Backup snapshot | `etcdctl snapshot save` + TLS certs | PASS |
| Q10 | etcd | Restore from snapshot | `etcdutl snapshot restore` + manifest edit | PASS (2nd attempt) |
| Q11 | kubeconfig | Create kubeconfig for new user | `kubectl config set-cluster/credentials/context` | PASS (2nd attempt) |
| Q12 | Health | Cluster health check — write to file | `kubectl get nodes/pods` + filters | PASS |
| Q13 | Certs | etcd TLS cert inspection | `openssl x509 -enddate/-subject -noout` | PASS |
| Q14 | Certs | Apiserver etcd config inspection | `grep etcd /etc/kubernetes/manifests/kube-apiserver.yaml` | PASS |
| Q15 | Certs | Apiserver cert SANs inspection | `openssl x509 -text` + grep SANs | PASS |
| Q16 | Helm | Helm repo add + install | `helm repo add` + `helm install --version` | PASS |
| Q17 | Helm | Helm upgrade + rollback | `helm upgrade/history/rollback` | PASS |
| Q19 | CNI/Runtime | Identify CNI + container runtime | `/etc/cni/net.d/` + node annotations | PASS (2nd attempt) |
| Q20 | CNI/Runtime | Fix NotReady node — CNI config missing | Restore `.conflist` file | PASS |
| Q22 | CRDs | Create CRD | YAML from docs + `kubectl apply` | PASS |
| Q23 | CRDs | Count + filter CRDs | `kubectl get crd --no-headers \| wc -l` | PASS |
| Q24 | CRDs | CRD lifecycle — cascade delete | Delete CRD → all CRs deleted | PASS |

## Mistakes & Lessons Learned

### 1. Missing `kubeadm upgrade node` on worker (Q8) — 3 attempts
- **Mistake:** Worker upgrade file omitted `kubeadm upgrade node` and kubeadm package upgrade
- **Fix:** Worker sequence: kubeadm pkg → `kubeadm upgrade node` → kubelet+kubectl pkg → reload → restart
- **Key:** Worker uses `kubeadm upgrade node`, NOT `kubeadm upgrade apply`

### 2. etcd restore — edited manifest while etcd running (Q10)
- **Mistake:** Updated etcd.yaml data-dir while etcd was running. etcd restarted and overwrote restored data with fresh empty cluster
- **Fix:** Move manifest out FIRST → restore → edit manifest → move back
- **Pattern:** `mv manifest /tmp → etcdutl restore → sed edit → mv manifest back`

### 3. Forgot `--kubeconfig=` flag (Q11)
- **Mistake:** Ran `kubectl config set-credentials` and `set-context` without `--kubeconfig=<path>` — credentials went to default `~/.kube/config` instead of target file
- **Fix:** EVERY `kubectl config` command targeting a separate file needs `--kubeconfig=<path>`
- **Exam rule:** Miss the flag on any one command = 0 marks

### 4. Wrong CNI config file and CRI socket (Q19)
- **Mistake:** Wrote `calico-kubeconfig` (helper file) instead of `10-calico.conflist` (actual CNI config). Wrote NRI socket instead of CRI socket
- **Fix:** CNI config = `.conflist` or `.conf` file. CRI socket from node annotation: `kubeadm.alpha.kubernetes.io/cri-socket`

## Key Patterns by Sub-topic

### kubeadm Upgrade — Correct Order (from official docs)
```bash
# Control Plane:
kubeadm pkg upgrade → upgrade plan → upgrade apply → DRAIN → kubelet+kubectl pkg → reload → restart → UNCORDON

# Worker Node:
kubeadm pkg upgrade → kubeadm upgrade node → DRAIN → kubelet+kubectl pkg → reload → restart → UNCORDON
```
**NOTE:** Drain comes AFTER kubeadm upgrade, not before (per official docs).

### etcd Backup — One-liner
```bash
sudo ETCDCTL_API=3 etcdctl \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  snapshot save /path/to/backup.db
```
**Tip:** `grep -E "cert-file|key-file|trusted-ca" /etc/kubernetes/manifests/etcd.yaml` to find cert paths fast.

### etcd Restore — Atomic Sequence
```bash
sudo mv /etc/kubernetes/manifests/etcd.yaml /tmp/etcd.yaml
sudo etcdutl snapshot restore /path/to/backup.db --data-dir=/var/lib/etcd-restored
sudo sed -i 's|/var/lib/etcd|/var/lib/etcd-restored|g' /tmp/etcd.yaml
sudo mv /tmp/etcd.yaml /etc/kubernetes/manifests/etcd.yaml
```

### Kubeconfig — 4 Imperative Commands
```bash
kubectl config set-cluster <name> --server=... --certificate-authority=... --kubeconfig=<path>
kubectl config set-credentials <user> --client-certificate=... --client-key=... --kubeconfig=<path>
kubectl config set-context <ctx> --cluster=... --user=... --kubeconfig=<path>
kubectl config use-context <ctx> --kubeconfig=<path>
```

### Certificate Inspection — openssl Flags
```bash
openssl x509 -enddate -noout -in <cert>     # Expiry
openssl x509 -subject -noout -in <cert>     # Subject CN
openssl x509 -issuer -noout -in <cert>      # Issuer
openssl x509 -text -noout -in <cert> | grep -A1 "Subject Alternative Name"  # SANs
```

### Helm — 3 Command Patterns
```bash
helm repo add <name> <url> && helm repo update
helm install <release> <chart> -n <ns> --version <ver>
helm upgrade <release> <chart> -n <ns> --version <ver>
helm rollback <release> <revision> -n <ns>
helm history <release> -n <ns>
```

### CNI / Runtime — Where to Find
```bash
ls /etc/cni/net.d/*.conflist                                    # CNI config
kubectl get node <n> -o jsonpath='{.status.nodeInfo.containerRuntimeVersion}'  # Runtime
kubectl get node <n> -o jsonpath='{.metadata.annotations.kubeadm\.alpha\.kubernetes\.io/cri-socket}'  # CRI socket
```

### CRD — Minimal Template
```yaml
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: <plural>.<group>
spec:
  group: <group>
  versions:
    - name: v1
      served: true
      storage: true
      schema:
        openAPIV3Schema:
          type: object
  scope: Namespaced
  names:
    plural: <plural>
    singular: <singular>
    kind: <Kind>
```

## Efficiency Tips
- `grep "etcd" /etc/kubernetes/manifests/kube-apiserver.yaml` — all etcd flags in one shot
- `{ cmd1; cmd2; cmd3; } > file.txt` — write multiple lines without nano
- `kubectl get crd --no-headers | wc -l` — count any resource type
- `--no-headers | grep <filter> | awk '{print $1}'` — extract names to file
- Never use nano for kubeconfig — `kubectl config` commands are faster and error-free
