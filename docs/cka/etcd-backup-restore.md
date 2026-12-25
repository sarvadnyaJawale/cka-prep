# etcd Backup & Restore — CKA Quick Reference

> CKA exam weight: Part of "Cluster Architecture, Installation & Configuration" (25%)
> This topic appears on nearly every CKA exam.

## Step 1: Find the etcd cert paths

The CKA exam will tell you to check the etcd pod spec. On a kubeadm cluster:

```bash
# Look at the etcd static pod manifest
cat /etc/kubernetes/manifests/etcd.yaml
```

Find these 3 flags — you need them for every etcdctl command:

```
--trusted-ca-file=/etc/kubernetes/pki/etcd/ca.crt      # → --cacert
--cert-file=/etc/kubernetes/pki/etcd/server.crt         # → --cert
--key-file=/etc/kubernetes/pki/etcd/server.key           # → --key
```

Also note the endpoint:

```
--listen-client-urls=https://127.0.0.1:2379
```

## Step 2: Take a snapshot (backup)

```bash
# Always use ETCDCTL_API=3
export ETCDCTL_API=3

# Take the snapshot
sudo etcdctl snapshot save /tmp/etcd-backup.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key
```

### Verify the snapshot

```bash
sudo etcdctl snapshot status /tmp/etcd-backup.db --write-out=table
```

You should see a table with hash, revision, total keys, and total size.

### Common mistake: forgetting TLS flags

Without the 3 cert flags, etcdctl creates a temporary `.part` file
but never completes the snapshot. The file won't exist afterward.

## Step 3: Restore from snapshot

The restore process has 4 steps — order matters:

```bash
# 3a. Stop etcd by moving its manifest out
#     (kubelet watches /etc/kubernetes/manifests/ — removing the file stops the pod)
sudo mv /etc/kubernetes/manifests/etcd.yaml /tmp/etcd.yaml

# 3b. Wait for etcd pod to stop
sudo crictl ps | grep etcd
# Should return nothing — if etcd is still running, wait a few seconds and check again

# 3c. Remove old etcd data
sudo rm -rf /var/lib/etcd

# 3d. Restore snapshot to etcd data directory
sudo etcdctl snapshot restore /tmp/etcd-backup.db \
  --data-dir=/var/lib/etcd

# 3e. Restart etcd by moving manifest back
sudo mv /tmp/etcd.yaml /etc/kubernetes/manifests/etcd.yaml
```

### Wait and verify

```bash
# Wait ~15-30 seconds for etcd to restart, then:
kubectl get pods -n kube-system -l component=etcd
# Should show etcd-<node> Running

# Verify your data is restored
kubectl get namespaces
```

## Gotchas to remember

1. **TLS certs are mandatory** — without them, snapshot save silently fails
2. **--data-dir must be empty or non-existent** — that's why we rm -rf first
3. **Stop etcd before restoring** — move the manifest, don't just delete the data while etcd is running
4. **etcdctl, not etcdutl** — `etcdutl` is the newer tool but isn't installed on the host; `etcdctl` works for everything on the exam
5. **The snapshot file is binary** — `cat` shows nothing; use `etcdctl snapshot status` to verify it
6. **Restore does NOT need TLS flags** — only save does (restore reads a local file, not the server)

## Practice drill

Repeat this sequence at least 5 times before the exam:

```bash
# 1. Create test data
kubectl create namespace etcd-drill

# 2. Backup
sudo etcdctl snapshot save /tmp/etcd-drill.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key

# 3. Delete test data
kubectl delete namespace etcd-drill

# 4. Confirm it's gone
kubectl get namespace etcd-drill
# Should say: not found

# 5. Restore
sudo mv /etc/kubernetes/manifests/etcd.yaml /tmp/etcd.yaml
sudo rm -rf /var/lib/etcd
sudo etcdctl snapshot restore /tmp/etcd-drill.db --data-dir=/var/lib/etcd
sudo mv /tmp/etcd.yaml /etc/kubernetes/manifests/etcd.yaml

# 6. Wait ~20 seconds, then verify
kubectl get namespace etcd-drill
# Should show: Active — the namespace is back
```
