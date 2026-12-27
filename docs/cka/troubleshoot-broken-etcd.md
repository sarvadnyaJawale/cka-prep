# CKA Quick Reference: Fix Broken etcd

## Symptom

```bash
kubectl get nodes
# hangs... then timeout, or:
# The connection to the server <IP>:6443 was refused
```

Entire cluster is unresponsive. kubelet and containerd are running.

## Decision Tree

```
kubectl hangs or connection refused
  → SSH into control plane
    → sudo crictl ps -a | grep -E 'etcd|apiserver'
      → etcd crashing/restarting?
        → crictl logs → read the error
          → "listen-client-urls" mismatch  → fix port in etcd.yaml
          → "data-dir" error               → fix --data-dir or hostPath
          → "cert" error                   → fix cert paths
      → etcd running but apiserver crashing?
        → it's an apiserver problem, see troubleshoot-broken-apiserver.md
      → both crashing?
        → fix etcd first (apiserver depends on etcd)
```

## Fix ONE Thing at a Time

This is the most important rule. When the cluster is down:

1. **Read the error** from `crictl logs` — it names the exact broken value
2. **Fix only that value** in the manifest
3. **Wait 15-30s** — kubelet auto-restarts the static pod
4. **Verify** — does it work now?
5. **Still broken?** — read the NEW error, fix that ONE thing

**Never edit multiple manifests at once.** Each unnecessary edit risks
introducing a new break (e.g., putting a URL in `--advertise-address`
which expects a bare IP).

## Exam Speed Approach (~3 minutes)

```bash
# 1. SSH into control plane (10s)
ssh cp1

# 2. Check containers (20s)
sudo crictl ps -a | grep -E 'etcd|apiserver'

# 3. Read the crashing container's logs (15s)
sudo crictl logs $(sudo crictl ps -a --name etcd -q | head -1)
# e.g., "serving client traffic on 127.0.0.1:9999"
# but apiserver expects 127.0.0.1:2379 → port mismatch

# 4. Fix the manifest (30s)
sudo vi /etc/kubernetes/manifests/etcd.yaml
# /9999 → fix to 2379 → :wq

# 5. Wait + verify (30s)
sleep 20 && kubectl get nodes
```

## Real Values from This Cluster

| Field | Value |
|-------|-------|
| Control plane node | cp1 (10.97.0.119) |
| etcd manifest | `/etc/kubernetes/manifests/etcd.yaml` |
| Correct listen-client-urls | `https://127.0.0.1:2379,https://10.97.0.119:2379` |
| etcd data dir | `/var/lib/etcd` |
| etcd certs dir | `/etc/kubernetes/pki/etcd/` |

## kube-apiserver Flag Formatting Guide

These flags are where most accidental breaks happen during fixes:

| Flag | Format | Example | NOT |
|------|--------|---------|-----|
| `--advertise-address` | Bare IP only | `10.97.0.119` | `https://10.97.0.119:6443` |
| `--etcd-servers` | Full URL with port | `https://127.0.0.1:2379` | `127.0.0.1:2379` |
| `--secure-port` | Port number only | `6443` | `https://...:6443` |
| `--service-cluster-ip-range` | CIDR notation | `10.96.0.0/12` | `10.96.0.0` |
| `--bind-address` | IP only | `0.0.0.0` | `https://0.0.0.0` |

**Docs**:
- [etcd administration](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [kube-apiserver reference](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/)
- [Static pod debugging](https://kubernetes.io/docs/tasks/debug/debug-cluster/#debugging-the-control-plane)

## Common Mistakes

1. **Editing multiple manifests at once** — fix etcd first, verify, then move on.
   Editing apiserver while fixing etcd risks breaking a working component.
2. **Confusing flag formats** — `--advertise-address` takes bare IP,
   `--etcd-servers` takes full URL. Mixing them up crashes the component.
3. **Not checking crictl logs** — the error message tells you exactly what's
   wrong. Don't guess — read the logs.
4. **Fixing the wrong component** — if etcd is down, the apiserver can't
   connect to it. That's NOT an apiserver problem. Fix etcd.
5. **Not waiting long enough** — static pod restarts take 15-30s after
   manifest change. Be patient.

## Related Docs

- [troubleshoot-broken-apiserver.md](troubleshoot-broken-apiserver.md) — when apiserver is broken but etcd is fine
- [troubleshoot-broken-scheduler.md](troubleshoot-broken-scheduler.md) — when scheduler is broken (pods Pending)
- [etcd-backup-restore.md](etcd-backup-restore.md) — backup/restore procedures
