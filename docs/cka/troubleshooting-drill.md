# CKA Troubleshooting Domain Drill — Reference (30% Weight)

## Drill Summary

| Q# | Sub-topic | Task | Key Command | Result |
|----|-----------|------|-------------|--------|
| Q1 | Cluster Components | Worker node NotReady — fix kubelet | `systemctl enable --now kubelet` | PASS (missed enable) |
| Q2 | Cluster Components | Broken kube-apiserver — wrong etcd port | `crictl logs` → fix manifest | PASS |
| Q3 | Cluster Components | Broken kube-scheduler — wrong kubeconfig | `crictl ps -a` → fix manifest | PASS |
| Q4 | Monitoring | Find highest CPU/memory pod | `kubectl top pods -A --sort-by=cpu` | PASS |
| Q5 | Monitoring | Find highest CPU/memory node | `kubectl top nodes --sort-by=memory` | PASS (wrong filename) |
| Q6 | Monitoring | Broken metrics-server — bad TLS flag | Remove `--tls-cert-file` arg | PASS |
| Q7 | Container Logs | Crashed pod logs — `--previous` | `kubectl logs <pod> -p \| tail -1` | PASS (wrote all lines first) |
| Q8 | Container Logs | Multi-container pod logs — `-c` flag | `kubectl logs <pod> -c <container> --tail=3` | PASS |
| Q9 | Container Logs | Sidecar logging from shared volume | Export → add sidecar → delete → recreate | PASS |
| Q10 | Services & Networking | Service no endpoints — selector+port fix | `kubectl edit svc` fix selector+targetPort | PASS |
| Q11 | Services & Networking | CoreDNS CrashLoopBackOff — invalid plugin | `kubectl edit cm coredns` remove bad line | PASS |
| Q12 | Services & Networking | NetworkPolicy blocking DNS egress | Add port 53 UDP+TCP egress rule | PASS |

## Mistakes & Lessons Learned

### 1. kubelet enable --now (Q1)
- **Mistake:** Restarted kubelet but didn't enable it — won't persist across reboot
- **Fix:** `sudo systemctl enable --now kubelet` — one command for start + persist
- **Exam rule:** Always `enable --now`, never just `restart`

### 2. Wrong filename (Q5)
- **Mistake:** Wrote to `high-memory-node.txt` instead of `high-mem-node.txt`
- **Fix:** Copy-paste filenames from the question
- **Pattern:** 6th naming error across all drills — #1 exam risk

### 3. Wrote all lines instead of last line (Q7)
- **Mistake:** Task said "write the last line" but wrote all 4 lines
- **Fix:** Use `| tail -1` or `--tail=1` to extract exactly what's asked
- **Exam rule:** Read requirements carefully — "last line" ≠ "all lines"

## Key Patterns by Sub-topic

### Cluster Components — Static Pod Troubleshooting Loop
```bash
# 1. Check what's crashed
sudo crictl ps -a | grep <component>

# 2. Get the error
sudo crictl logs <container-id> 2>&1 | tail -5

# 3. Fix the manifest
sudo vi /etc/kubernetes/manifests/<component>.yaml

# 4. Wait — kubelet auto-restarts static pods
kubectl get nodes  # or kubectl get pods -n kube-system
```

### Monitoring — kubectl top One-liners
```bash
# Highest CPU pod (all namespaces) → file
kubectl top pods -A --sort-by=cpu --no-headers | head -1 | awk '{print $2}' > /path/to/file

# Highest memory node → file
kubectl top nodes --sort-by=memory --no-headers | head -1 | awk '{print $1}' > /path/to/file

# Broken metrics-server: check logs, fix deployment args
kubectl logs deploy/metrics-server -n kube-system
kubectl -n kube-system edit deploy metrics-server
```

### Container Logs — Key Flags
```bash
# Previous (crashed) instance
kubectl logs <pod> -p

# Specific container in multi-container pod
kubectl logs <pod> -c <container-name>

# Last N lines
kubectl logs <pod> --tail=N

# Label selector (skip finding pod name)
kubectl logs -l k8s-app=kube-dns -n kube-system

# Deployment shortcut
kubectl logs deploy/<name>
```

### Sidecar Logging Pattern
```yaml
# Add to pod spec — shares emptyDir volume with app container
- name: log-streamer
  image: busybox:1.36
  command: ["/bin/sh", "-c", "tail -f /var/log/app/access.log"]
  volumeMounts:
  - name: log-volume
    mountPath: /var/log/app
```
Pod is immutable — must export → edit → delete → recreate. Use `kubectl replace --force -f` for one-command delete+recreate.

### Services & Networking Troubleshooting
```bash
# No endpoints? Check selector vs pod labels
kubectl get svc <name> -o wide
kubectl get pods --show-labels

# CoreDNS broken? Check logs, fix ConfigMap
kubectl logs -l k8s-app=kube-dns -n kube-system
kubectl -n kube-system edit cm coredns

# NetworkPolicy DNS egress rule (MUST include)
egress:
- to:
  - namespaceSelector: {}
  ports:
  - protocol: UDP
    port: 53
  - protocol: TCP
    port: 53
```

## Efficiency Tips
| Tip | Saves |
|-----|-------|
| `systemctl enable --now` | One command instead of start + enable |
| `crictl ps -a` then `crictl logs` | Skip journalctl for static pods |
| `kubectl logs deploy/<name>` | Skip finding pod name |
| `kubectl logs -l <label>` | Use label selector for any workload |
| `-p` instead of `--previous` | Shorter flag for crashed pod logs |
| `--tail=N` instead of `\| tail -N` | API-side filtering, faster on large logs |
| `kubectl top --no-headers \| head -1 \| awk` | One-liner to file |
| `kubectl replace --force -f` | Delete + recreate in one command |
| `--force --grace-period=0` | Instant pod deletion |

## Recurring Naming Errors (All Drills Combined)
| # | Drill | Question | Error |
|---|-------|----------|-------|
| 1 | Workloads Q5 | PV name | `log-pv` → `logs-pv` |
| 2 | Workloads Q6 | ConfigMap name | `app-config` → `webapp-config` |
| 3 | Workloads Q11 | Container name | `log-saver` → `logger` |
| 4 | Workloads Q12 | Container name | `sidecar` → `log-collector` |
| 5 | S&N Q7 | Service name | `web-services` → `httpd-svc` (3 attempts) |
| 6 | S&N Q11 | HTTPRoute name | `stop-route` → `shop-route` |
| 7 | Troubleshooting Q5 | File name | `high-memory-node.txt` → `high-mem-node.txt` |
