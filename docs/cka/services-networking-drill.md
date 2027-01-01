# CKA Services & Networking — Practice Drill Reference (Q1-Q18) COMPLETE

**Domain weight:** 20% | **Exam date:** Jan 2, 2027
**Lab:** 3-node kubeadm cluster (cp1, worker1, worker2) on Multipass, Kubernetes v1.31.14

---

## Drill Summary

| Q | Topic | Sub-topic | Result | Mistakes | PYQ Source |
|---|-------|-----------|--------|----------|------------|
| Q1 | Pod-to-pod connectivity | Pod Connectivity | PASS | None | techiescamp, KodeKloud |
| Q2 | Troubleshoot broken Service | Pod Connectivity | PASS | None | shoeb.off 2026, KodeKloud |
| Q3 | DNS resolution audit | Pod Connectivity | PASS | None | techiescamp, Killer.sh |
| Q4 | NetworkPolicy allow from label | NetworkPolicy | PASS | None | dilancs 2025, shoeb.off 2026 |
| Q5 | Default-deny + namespace allow | NetworkPolicy | PASS (2nd try) | YAML colon typo: `- from` instead of `- from:` | dilancs 2025, shoeb.off 2026 |
| Q6 | Troubleshoot blocked traffic | NetworkPolicy | PASS | None | KodeKloud, techiescamp |
| Q7 | ClusterIP Service | Service Types | PASS (4th try) | Named service wrong 3 times | shoeb.off 2026, techiescamp |
| Q8 | NodePort on specific port | Service Types | PASS | None | shoeb.off 2026, KodeKloud |
| Q9 | Troubleshoot no endpoints | Service Types | PASS | None | techiescamp, Killer.sh |
| Q10 | HTTPRoute creation | Gateway API | PASS | None | dilancs 2025, KodeKloud |
| Q11 | Host-based routing | Gateway API | PASS (2nd try) | Typo: `stop-route` instead of `shop-route` | KodeKloud, Killer.sh |
| Q12 | Troubleshoot HTTPRoute | Gateway API | PASS | None | KodeKloud, Killer.sh |
| Q13 | Ingress path-based routing | Ingress | PASS | None | shoeb.off 2026, techiescamp |
| Q14 | Ingress TLS termination | Ingress | PASS | None | KodeKloud, Killer.sh |
| Q15 | Troubleshoot broken Ingress | Ingress | PASS | None | KodeKloud, Killer.sh |
| Q16 | Verify DNS resolution | CoreDNS | PASS | None | techiescamp, Killer.sh |
| Q17 | Troubleshoot CoreDNS | CoreDNS | PASS | Removed `forward` plugin (should only remove broken line) | KodeKloud, techiescamp |
| Q18 | Custom DNS entry | CoreDNS | PASS | None | KodeKloud, techiescamp |

---

## Mistakes Made & Lessons Learned

### 1. YAML Colon Trap — `- from` vs `- from:` (Q5)

**What happened:** NetworkPolicy YAML had `- from` without a colon. Error: `mapping values are not allowed in this context`.

**Root cause:** YAML treats `from` without colon as a scalar, then the next line's `- namespaceSelector:` becomes invalid mapping inside a scalar.

**Lesson:** Always put a colon after mapping keys in YAML. This is easy to miss under time pressure.

```yaml
# WRONG
  ingress:
  - from
    - namespaceSelector:

# CORRECT
  ingress:
  - from:
    - namespaceSelector:
```

### 2. Service Named Wrong — 3 Attempts (Q7)

**What happened:** Task asked for `httpd-svc`. Created `web-services` (namespace name), then `web-service` (singular), then finally `httpd-svc`.

**Root cause:** `kubectl expose` defaults service name to deployment name (`httpd-app`). Without `--name=httpd-svc`, you get the wrong name.

**Lesson:** Read the required name FIRST, then build the command around it:
```bash
# Always use --name= when the service name differs from the deployment
kubectl expose deploy httpd-app --name=httpd-svc --port=8080 --target-port=80
```

### 3. HTTPRoute Name Typo — `stop-route` Instead of `shop-route` (Q11)

**What happened:** Task asked for `shop-route`. Created `stop-route` — a simple typo.

**Lesson:** This is the 5th naming error across all drills. On exam day: read the name from the question, type it, then build the rest of the YAML.

### 4. Removed `forward` Plugin During CoreDNS Fix (Q17)

**What happened:** CoreDNS Corefile had `INVALID_PLUGIN_DOES_NOT_EXIST`. Instead of removing just the bad line, I also removed the `forward . /etc/resolv.conf` block.

**Root cause:** Used export→edit→apply workflow which led to editing more than needed.

**Lesson:** Only remove what the logs say is broken. `kubectl edit configmap coredns` → search for the error (`/INVALID`) → delete that line (`dd`) → save (`:wq`). The `forward` plugin handles external DNS resolution.

---

## Key Gotchas by Sub-topic

### NetworkPolicy
| Gotcha | Rule |
|--------|------|
| NP ports match **container port**, not Service port | Service translates 6379→80, but NP must say `port: 80` |
| Default-deny = `podSelector: {}` + `policyTypes: [Ingress]` | Empty podSelector matches ALL pods in namespace |
| `namespaceSelector` needs namespace labels | Label the namespace first: `kubectl label ns monitoring purpose=monitoring` |
| Selector is subset match | Pod can have extra labels; every label in selector must exist on pod |
| `from:` entries logic | Two entries in `from:[]` = OR. Keys in same entry = AND |

### Service Types
| Gotcha | Rule |
|--------|------|
| `kubectl expose` defaults name to deployment name | Use `--name=` flag for custom names |
| `kubectl expose --type=NodePort` can't set nodePort | Need YAML or `kubectl create service nodeport` for specific port |
| No endpoints = selector mismatch | Compare pod labels with `kubectl get svc -o yaml` selector |
| Service port vs targetPort vs containerPort | Service `port` = what clients use; `targetPort` = pod container port |

### Gateway API
| Gotcha | Rule |
|--------|------|
| `parentRefs.name` must match exact Gateway name | Typo = route doesn't attach |
| `hostnames` must match Gateway listener hostname | Mismatched hostname = route ignored |
| `backendRefs` name must match exact Service name | And port must match Service port, not container port |
| Gateway API is new to CKA 2025+ | `kubectl explain httproute.spec` for field reference |

### Ingress
| Gotcha | Rule |
|--------|------|
| `ingressClassName` must match available IngressClass | `kubectl get ingressclass` to check |
| Test with `curl -H "Host: hostname" http://<ingress-IP>/` | Fake hostnames don't resolve via DNS |
| TLS Secret type = `kubernetes.io/tls` | `kubectl create secret tls <name> --cert=tls.crt --key=tls.key` |
| `describe ingress` shows endpoint errors | `<error: services "x" not found>` = wrong backend name |

### CoreDNS
| Gotcha | Rule |
|--------|------|
| `kubectl edit configmap coredns -n kube-system` | Fastest fix — don't export→edit→apply |
| `rollout restart deploy coredns -n kube-system` | Faster than deleting pods individually |
| `hosts` plugin needs `fallthrough` | Without it, non-matching queries return NXDOMAIN |
| `logs -l k8s-app=kube-dns` | Logs all CoreDNS pods at once without finding pod names |
| Only remove the broken line | Don't remove `forward` plugin unless it's the problem |

---

## Efficiency Tips for Exam

### Imperative Commands
```bash
# ClusterIP Service
kubectl expose deploy <name> --name=<svc-name> --port=80 --target-port=80

# NodePort (random port)
kubectl expose deploy <name> --name=<svc-name> --type=NodePort --port=80

# TLS Secret
kubectl create secret tls <name> --cert=tls.crt --key=tls.key -n <ns>

# Ingress (imperative)
kubectl create ingress <name> --class=nginx \
  --rule="host.example.com/path=svc:port" -n <ns>

# Test pod for DNS/connectivity
kubectl run test --image=busybox:1.36 --rm -it --restart=Never -- nslookup <svc>.<ns>.svc.cluster.local
```

### DNS Verification One-liner
```bash
kubectl exec dns-test -- sh -c \
  'for svc in web-svc.ns1 api-svc.ns2 db-svc.ns3; do
    IP=$(nslookup $svc.svc.cluster.local | awk "/Address/ && !/10.96.0.10/{print \$NF}");
    echo "${svc%%.*}:$IP";
  done' > dns-audit.txt
```

### CoreDNS Troubleshooting Sequence
```bash
k -n kube-system get pods -l k8s-app=kube-dns          # Status?
k -n kube-system logs -l k8s-app=kube-dns --tail=10    # Error?
k -n kube-system edit configmap coredns                 # Fix Corefile
k -n kube-system rollout restart deploy coredns         # Restart
```

---

## Recurring Pattern: Resource Naming Errors

This was the #1 issue across both Workloads and Services & Networking drills — **10 instances total**:

| Drill | Question | Asked For | Created | Type |
|-------|----------|-----------|---------|------|
| Workloads Q9 | `log-sidecar` | `sidecar` | Wrong name |
| Workloads Q11 | `processor` | `data-processor` | Wrong name |
| Workloads Q12 | `backup` | `db-backup` | Wrong name |
| S&N Q5 | `- from:` | `- from` | YAML typo |
| S&N Q7 | `httpd-svc` | `web-services` | Wrong name (3x) |
| S&N Q11 | `shop-route` | `stop-route` | Typo |

**Exam-day rule:** Read the required name from the question. Type it first. Build the rest around it.
