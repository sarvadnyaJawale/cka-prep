# CKA Quick Reference: Troubleshoot Node NotReady

**Exam weight**: Part of Troubleshooting domain (30%)
**Time target**: 5 minutes
**Docs**: https://kubernetes.io/docs/tasks/debug/debug-cluster/

## Step 1: Identify the NotReady Node

```bash
kubectl get nodes
# Look for STATUS = NotReady

kubectl describe node <node-name> | grep -A5 "Conditions"
# The Ready condition message often tells you the cause directly
```

## Step 2: SSH and Triage

```bash
ssh <node>
sudo systemctl status kubelet
```

- **kubelet dead/crash-looping** → Step 3A
- **kubelet running but NotReady** → Step 3B

## Step 3A: Kubelet Not Running (Most Common)

```bash
# Always start here — the error tells you the fix
sudo journalctl -u kubelet -n 30
```

### Cause: Missing or wrong config path

```bash
# Check what path kubelet expects
cat /etc/systemd/system/kubelet.service.d/10-kubeadm.conf
# Look for --config flag — does that file exist?

# Fix: either restore the file or fix the path
# To regenerate config.yaml from cluster ConfigMap (worker node):
kubectl --kubeconfig=/etc/kubernetes/kubelet.conf \
  get cm kubelet-config -n kube-system -o jsonpath='{.data.kubelet}' \
  | sudo tee /var/lib/kubelet/config.yaml

# Then restart
sudo systemctl daemon-reload
sudo systemctl restart kubelet
```

### Cause: Missing certificate

```bash
# Check which cert is missing from the error message
ls -la /var/lib/kubelet/pki/
ls -la /etc/kubernetes/pki/
```

| File | Node-specific? | Fix |
|------|---------------|-----|
| `/etc/kubernetes/pki/ca.crt` | No | Copy from any node — it's the cluster CA |
| `/var/lib/kubelet/pki/kubelet-client-*.pem` | **Yes** | Restart kubelet with `rotateCertificates: true` in config.yaml |
| `/etc/kubernetes/kubelet.conf` | **Yes** | Cannot copy — contains node identity. Need `kubeadm reset + join` |

### Cause: Wrong config value (bad port, bad address)

```bash
# journalctl will show bind/port errors
# Fix the value in /var/lib/kubelet/config.yaml
sudo vi /var/lib/kubelet/config.yaml
sudo systemctl restart kubelet
```

## Step 3B: Kubelet Running but Node NotReady

### Check container runtime

```bash
sudo systemctl status containerd
# If dead:
sudo systemctl start containerd
# Node should become Ready within 30 seconds
```

### Check CNI plugin

```bash
ls /etc/cni/net.d/
# If empty → CNI not installed or was removed
# Apply the CNI manifest (exam provides the URL)
# For Calico:
kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.28.0/manifests/calico.yaml
```

## Step 4: Verify

```bash
kubectl get nodes
# Confirm: STATUS = Ready
```

## Last Resort: kubeadm reset + rejoin

Only when multiple node-specific files are missing (kubelet.conf + certs):

```bash
# On the broken worker node:
sudo kubeadm reset -f
# Clean up CNI
sudo rm -rf /etc/cni/net.d/

# On control plane — generate join command:
kubeadm token create --print-join-command

# On the worker — rejoin:
sudo <paste-join-command>

# Verify:
kubectl get nodes
# Wait for CNI pod to schedule — node goes Ready
```

## Cert Rotation Auto-Heal Trick

If `kubelet.conf` has corrupted `client-certificate-data` but the cert file at
`/var/lib/kubelet/pki/kubelet-client-current.pem` is valid:

```bash
# Ensure rotateCertificates is enabled
grep rotateCertificates /var/lib/kubelet/config.yaml
# Should show: rotateCertificates: true

# If the .pem symlink was renamed, restore it
sudo mv /var/lib/kubelet/pki/kubelet-client-current.pem.bak \
       /var/lib/kubelet/pki/kubelet-client-current.pem

# Restart — kubelet switches from embedded cert to file-based cert
sudo systemctl restart kubelet
```

This avoids a full `kubeadm reset + join` when only the embedded cert data is corrupted
but the actual cert file on disk is intact.

## Exam Gotchas

1. **Always `daemon-reload` after editing systemd files** — without it, kubelet restart uses the old config
2. **Never copy certs across nodes** — kubelet-client certs are node-specific, API server rejects mismatched identity
3. **`ca.crt` IS safe to copy** — it's the same cluster-wide
4. **Check containerd before CNI** — takes 5 seconds, rules out the runtime
5. **`crictl` when kubectl is dead** — if API server is down, kubectl won't work
6. **Don't reboot** — exam explicitly says fix without reboot
7. **`rotateCertificates: true` is your safety net** — if the cert file exists on disk, kubelet uses it even if kubelet.conf is damaged
