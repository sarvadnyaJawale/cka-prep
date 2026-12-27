# CKA Quick Reference: Kubernetes Certificate Map

Every cert in one line — what it is, who uses it, where it lives.

## Control Plane: `/etc/kubernetes/pki/`

| File | What it does | Who uses it | Node-specific? |
|------|-------------|-------------|----------------|
| `ca.crt` | Cluster root CA — verifies all other certs | Everyone (apiserver, kubelet, kubectl) | NO — same on all nodes |
| `ca.key` | Signs new certs — the master key | kubeadm only (kept on control plane) | YES — control plane only |
| `apiserver.crt` | API server's TLS identity — proves "I am the API server" | kube-apiserver serves this to clients | YES — has CP node's IP as SAN |
| `apiserver.key` | API server's private key — pairs with apiserver.crt | kube-apiserver | YES — control plane only |
| `apiserver-kubelet-client.crt` | API server uses this to talk TO kubelets (e.g., `kubectl logs`) | kube-apiserver as a client | YES — control plane only |
| `apiserver-kubelet-client.key` | Private key for above | kube-apiserver | YES — control plane only |
| `apiserver-etcd-client.crt` | API server uses this to talk TO etcd | kube-apiserver as etcd client | YES — control plane only |
| `apiserver-etcd-client.key` | Private key for above | kube-apiserver | YES — control plane only |
| `front-proxy-ca.crt` | CA for the aggregation layer (API extensions) | kube-apiserver, extension servers | NO — same cluster-wide |
| `front-proxy-ca.key` | Signs front-proxy client certs | kubeadm | YES — control plane only |
| `front-proxy-client.crt` | API server's identity when proxying to extension APIs | kube-apiserver | YES — control plane only |
| `front-proxy-client.key` | Private key for above | kube-apiserver | YES — control plane only |
| `sa.key` | Signs ServiceAccount tokens | kube-controller-manager | YES — control plane only |
| `sa.pub` | Verifies ServiceAccount tokens | kube-apiserver | YES — control plane only |

## Control Plane: `/etc/kubernetes/pki/etcd/`

| File | What it does | Who uses it | Node-specific? |
|------|-------------|-------------|----------------|
| `ca.crt` | etcd's own CA — separate from cluster CA | etcd, apiserver (as etcd client) | NO — same across etcd members |
| `ca.key` | Signs etcd certs | kubeadm | YES — control plane only |
| `server.crt` | etcd's TLS identity — proves "I am etcd" | etcd serves this | YES — has node IP as SAN |
| `server.key` | Private key for above | etcd | YES |
| `peer.crt` | etcd uses this to talk to other etcd members | etcd peer communication | YES — has node IP as SAN |
| `peer.key` | Private key for above | etcd | YES |
| `healthcheck-client.crt` | Used by liveness probes to check etcd health | kubelet health checks | YES — control plane only |
| `healthcheck-client.key` | Private key for above | kubelet | YES |

## Worker Nodes: `/var/lib/kubelet/pki/`

| File | What it does | Who uses it | Node-specific? |
|------|-------------|-------------|----------------|
| `kubelet-client-current.pem` | Kubelet's identity to API server — "I am worker1" | kubelet as API client | **YES — contains node name, NEVER copy across nodes** |
| `kubelet-client-<date>.pem` | Actual cert file (symlinked by current.pem) | kubelet (via symlink) | YES |
| `kubelet.crt` | Kubelet's TLS serving cert — for when API server talks TO kubelet | kubelet serves this | YES — has node IP |
| `kubelet.key` | Private key for kubelet's serving cert | kubelet | YES |

## Worker Nodes: `/etc/kubernetes/`

| File | What it does | Who uses it | Node-specific? |
|------|-------------|-------------|----------------|
| `pki/ca.crt` | Copy of cluster CA — verifies API server identity | kubelet | NO — safe to copy |
| `kubelet.conf` | Kubeconfig with embedded or referenced client cert | kubelet | **YES — contains node-specific cert data** |

## The Golden Rule: What Can You Copy?

```
SAFE to copy across nodes:
  ✓ ca.crt (cluster CA)         — same on every node
  ✓ etcd/ca.crt (etcd CA)       — same on every etcd member
  ✓ front-proxy-ca.crt          — same cluster-wide

NEVER copy across nodes:
  ✗ kubelet-client-current.pem  — contains node identity (worker1 ≠ worker2)
  ✗ kubelet.conf                — references node-specific certs
  ✗ apiserver.crt               — has node IP in SAN
  ✗ etcd/server.crt             — has node IP in SAN
  ✗ etcd/peer.crt               — has node IP in SAN
  ✗ Any .key file               — private keys never leave their node
```

## Exam Cheat Sheet: "Which cert is broken?"

| Error message you see | Broken cert | Where to look |
|----------------------|-------------|---------------|
| `unable to load client CA file` | ca.crt path wrong | `/var/lib/kubelet/config.yaml` → `clientCAFile` |
| `certificate signed by unknown authority` | ca.crt missing or wrong | Copy from control plane |
| `nodes "worker1" is forbidden: node "worker2"` | Copied kubelet-client cert from wrong node | `kubeadm reset + join` to regenerate |
| `tls: bad certificate` | Expired or mismatched cert | Check expiry: `openssl x509 -in <cert> -noout -enddate` |
| `dial tcp 127.0.0.1:2379: connection refused` | Not a cert issue — wrong port | Check `--etcd-servers` or `--listen-client-urls` |

## Check Certificate Expiry

```bash
# Check all kubeadm-managed certs at once
sudo kubeadm certs check-expiration

# Check a single cert
openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -enddate -subject

# Renew all certs (before they expire)
sudo kubeadm certs renew all
```

## How Cert Rotation Works

kubelet has `rotateCertificates: true` in `/var/lib/kubelet/config.yaml`:
- Kubelet auto-requests a new cert before expiry
- Creates a new `kubelet-client-<date>.pem` and updates the `current` symlink
- If `kubelet.conf` has corrupted embedded cert data but the `.pem` file is valid,
  restarting kubelet makes it switch to the file-based cert (auto-heal)
