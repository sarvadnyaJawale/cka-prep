# Kubeadm Cluster Upgrade v1.30 → v1.31 — CKA Quick Reference

> CKA exam weight: Part of "Cluster Architecture, Installation & Configuration" (25%)
> Upgrade questions appear frequently on the CKA exam.

## Doc Reference

- **Primary:** https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/
- **Installing kubeadm (apt repo setup):** https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/install-kubeadm/#installing-kubeadm-kubelet-and-kubectl

## Upgrade Order (NEVER skip this)

```
Control plane first → Workers one at a time
kubeadm first → upgrade plan/apply → kubelet + kubectl → restart kubelet
```

Never upgrade workers before the control plane. Never upgrade kubelet before kubeadm.

---

## Stage 1: Upgrade Control Plane (cp1)

### 1a. Add the v1.31 apt repository

```bash
# Add the new Kubernetes v1.31 repo signing key
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.31/deb/Release.key | \
  sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring-v1.31.gpg

# Add the v1.31 apt source
echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring-v1.31.gpg] https://pkgs.k8s.io/core:/stable:/v1.31/deb/ /' | \
  sudo tee /etc/apt/sources.list.d/kubernetes-v1.31.list

sudo apt-get update
```

### 1b. Upgrade kubeadm first

```bash
# Unhold kubeadm
sudo apt-mark unhold kubeadm

# Install kubeadm v1.31
sudo apt-get install -y kubeadm

# Re-hold kubeadm
sudo apt-mark hold kubeadm

# Verify
kubeadm version
# Should show v1.31.x
```

### 1c. Plan the upgrade (see what will happen)

```bash
sudo kubeadm upgrade plan
```

This shows the current and target versions, and what components will be upgraded.
On the exam, they may ask you to run this first.

### 1d. Apply the upgrade

```bash
# Replace v1.31.x with the exact version shown by upgrade plan
sudo kubeadm upgrade apply v1.31.14
```

This upgrades: kube-apiserver, kube-controller-manager, kube-scheduler, etcd, CoreDNS, kube-proxy.

### 1e. Upgrade kubelet and kubectl

```bash
# Unhold
sudo apt-mark unhold kubelet kubectl

# Install
sudo apt-get install -y kubelet kubectl

# Re-hold
sudo apt-mark hold kubelet kubectl

# Restart kubelet
sudo systemctl daemon-reload
sudo systemctl restart kubelet
```

### 1f. Verify control plane

```bash
kubectl get nodes
# cp1 should show v1.31.x and Ready
```

---

## Stage 2: Upgrade Each Worker (one at a time)

Repeat these steps for worker1, then worker2.

### 2a. Drain the worker (run from cp1)

```bash
# Safely evict all pods from the worker
kubectl drain worker1 --ignore-daemonsets --delete-emptydir-data
```

- `--ignore-daemonsets` — DaemonSet pods can't be evicted, skip them
- `--delete-emptydir-data` — allow eviction of pods using emptyDir volumes

### 2b. SSH into the worker

```bash
# From your host
multipass shell worker1
```

### 2c. Upgrade kubeadm on the worker

```bash
# Add v1.31 repo (same as control plane step 1a)
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.31/deb/Release.key | \
  sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring-v1.31.gpg

echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring-v1.31.gpg] https://pkgs.k8s.io/core:/stable:/v1.31/deb/ /' | \
  sudo tee /etc/apt/sources.list.d/kubernetes-v1.31.list

sudo apt-get update

sudo apt-mark unhold kubeadm
sudo apt-get install -y kubeadm
sudo apt-mark hold kubeadm
```

### 2d. Upgrade the node config

```bash
# On workers, use "upgrade node" (NOT "upgrade apply")
sudo kubeadm upgrade node
```

### 2e. Upgrade kubelet and kubectl on the worker

```bash
sudo apt-mark unhold kubelet kubectl
sudo apt-get install -y kubelet kubectl
sudo apt-mark hold kubelet kubectl

sudo systemctl daemon-reload
sudo systemctl restart kubelet
```

### 2f. Uncordon the worker (run from cp1)

```bash
# Make the worker schedulable again
kubectl uncordon worker1
```

### 2g. Verify

```bash
kubectl get nodes
# worker1 should show v1.31.x and Ready
```

### 2h. Repeat for worker2

Do steps 2a through 2g for worker2.

---

## Final verification

```bash
kubectl get nodes
# All 3 nodes should show v1.31.x and Ready

# Check all system pods are healthy
kubectl get pods -n kube-system
# All pods should be Running
```

---

## Gotchas to remember

1. **kubeadm first, kubelet second** — always upgrade kubeadm before running upgrade plan/apply, then upgrade kubelet
2. **`upgrade apply` on control plane, `upgrade node` on workers** — different commands, don't mix them up
3. **Drain before upgrading a worker** — prevents workload disruption
4. **Uncordon after upgrading** — otherwise the node stays unschedulable and no pods get placed on it
5. **`systemctl daemon-reload` before restart** — required after upgrading kubelet binary so systemd picks up any unit file changes
6. **Hold packages after installing** — prevents accidental upgrade via `apt upgrade`
7. **One worker at a time** — never drain both workers simultaneously or you lose all workload capacity
8. **Don't forget the apt repo** — v1.31 packages live in a different repo than v1.30; you must add the new repo first
