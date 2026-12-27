# CKA Quick Reference: Fix Broken kube-apiserver

## Symptom

```bash
kubectl get nodes
# The connection to the server <IP>:6443 was refused
```

kubectl commands fail entirely. Nodes and workloads are still running.

## Step 1: SSH into control plane and use crictl

kubectl is dead — you must use `crictl` to inspect containers directly.

```bash
ssh <control-plane-node>

# Check if apiserver pod/container exists
sudo crictl pods --name kube-apiserver
sudo crictl ps -a | grep apiserver

# If container exists, check its logs
sudo crictl logs <container-id>
```

## Step 2: Check the static pod manifest

kube-apiserver runs as a static pod managed by kubelet.

```bash
sudo cat /etc/kubernetes/manifests/kube-apiserver.yaml
```

Common broken flags to look for:
- `--etcd-servers=https://127.0.0.1:9999` — wrong port (should be `2379`)
- `--etcd-cafile` pointing to non-existent cert
- `--service-cluster-ip-range` wrong CIDR
- `--advertise-address` wrong IP

## Step 3: Fix and wait

```bash
sudo vi /etc/kubernetes/manifests/kube-apiserver.yaml
# Fix the broken flag value

# No restart needed — kubelet watches /etc/kubernetes/manifests/
# and auto-restarts the static pod when the file changes.
# Wait 10-30 seconds for the pod to come back.

# Verify apiserver container is running
sudo crictl pods --name kube-apiserver
sudo crictl ps | grep apiserver
```

## Step 4: Verify

```bash
kubectl get nodes
# All nodes should show Ready
```

## Real Values from This Cluster

| Field | Value |
|-------|-------|
| Control plane node | cp1 (10.97.0.119) |
| Manifest path | `/etc/kubernetes/manifests/kube-apiserver.yaml` |
| Correct etcd endpoint | `https://127.0.0.1:2379` |
| API server port | `6443` |
| etcd data dir | `/var/lib/etcd` |
| etcd certs | `/etc/kubernetes/pki/etcd/` |

## Exam Speed Approach (~3 minutes)

```bash
# 1. SSH in, check apiserver with crictl (30s)
sudo crictl pods --name kube-apiserver
sudo crictl logs $(sudo crictl ps -a --name kube-apiserver -q | head -1)

# 2. Read the error — it tells you exactly what's wrong (15s)
# e.g., "dial tcp 127.0.0.1:9999: connect: connection refused"

# 3. Fix the manifest (60s)
sudo vi /etc/kubernetes/manifests/kube-apiserver.yaml
# Search for the wrong value, fix it

# 4. Wait + verify (30s)
sleep 15 && kubectl get nodes
```

## Common Mistakes

1. **Trying kubectl to debug** — kubectl needs the API server. Use `crictl` instead.
2. **Restarting kubelet** — not needed. Kubelet auto-detects manifest changes.
3. **Confusing "can't connect to etcd" with "etcd is down"** — the API server
   failing to reach etcd doesn't mean etcd crashed. Check etcd separately:
   `sudo crictl pods --name etcd`
4. **Changing `127.0.0.1` to the node IP** — both work, but stick with what
   kubeadm set originally (`127.0.0.1`).
5. **Not waiting long enough** — kubelet can take 10-30s to detect the manifest
   change and restart the static pod.

## Other Control Plane Static Pods

Same diagnostic pattern applies to all of these:

| Component | Manifest | Common Break |
|-----------|----------|-------------|
| kube-apiserver | `kube-apiserver.yaml` | Wrong etcd port, bad cert path |
| kube-scheduler | `kube-scheduler.yaml` | Wrong secure-port |
| kube-controller-manager | `kube-controller-manager.yaml` | Wrong flag values |
| etcd | `etcd.yaml` | Wrong data-dir, cert paths |
