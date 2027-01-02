# CKA Exam — Mistakes Made During Practice & Gotchas to Review

## Practice Stats: 23/23 scenarios + 15/15 Workloads drill + 18/18 S&N drill + 12/12 Troubleshooting drill + 22/22 Cluster Arch drill | 3 hints, 1 assist, 4 Workloads mistakes, 4 S&N mistakes, 3 Troubleshooting mistakes, 4 Cluster Arch mistakes

---

## Mistakes I Made (Fix Before Exam)

### 1. Kustomize `resources` Points to DIRECTORY, Not Files
**Scenario 13 — needed hint**
```yaml
# WRONG — caused "file is not in or below" error
resources:
  - ../../base/deployment.yaml

# CORRECT — point to the base directory
resources:
  - ../../base
```
Kustomize resolves resources from a directory containing its own kustomization.yaml.

### 2. CRDs Require YAML — No Imperative kubectl create
**Scenario 14 — needed hint**
There is no `kubectl create customresourcedefinition` command. CRDs must be written as YAML and applied with `kubectl apply -f`. Use `kubectl explain <crd-resource>` after the CRD is installed to discover its fields.

### 3. Ingress Path Typo — Copy-Paste Error
**Scenario 17 — first attempt**
Both paths were set to `/app` instead of `/app` and `/api`. Copy-paste in the exam terminal is `Ctrl+Shift+C/V` — slow down and verify each path after pasting.

### 4. Ingress pathType: Exact vs Prefix
**Scenario 17 — second attempt**
```yaml
# WRONG — /app/dashboard returns 404
pathType: Exact

# CORRECT — /app/anything routes correctly
pathType: Prefix
```
pathType is almost always `Prefix` on the exam. `Exact` matches only the literal path.

### 5. CoreDNS — Edited ConfigMap But Didn't Restart
**Scenario 18 — needed assist**
Fixing the Corefile in the `coredns` ConfigMap is not enough — CoreDNS pods must be restarted:
```bash
kubectl rollout restart deployment coredns -n kube-system
```
The `reload` plugin auto-reloads in ~30s, but `rollout restart` is faster and more reliable in exam.

### 6. PVC Fix Direction — Read the Constraint
**Scenario 20 — exam note**
Task said "do NOT modify the PVC — fix the PV side." I deleted and recreated the PVC instead. In the exam, read the constraint carefully — if it says don't touch the PVC, delete the PV and recreate it with the matching storageClassName.

### 7. nodeSelector Evaluated Before Tolerations
**Scenario 23 — needed hint**
Added toleration to the Deployment but pod was still Pending. Forgot to label the node with `disk=ssd`. The scheduler checks nodeSelector FIRST — if no node matches the selector, tolerations are never evaluated.
```bash
# Fix: label the node
kubectl label node worker2 disk=ssd
# THEN the toleration takes effect
```

### 8. Fix ONE Thing at a Time
**Scenario 6 (etcd) — needed hint**
Over-corrected by editing both `etcd.yaml` AND `kube-apiserver.yaml` and changing a flag that wasn't broken. Every unnecessary edit risks introducing a new break. Exam rule: read error → fix ONLY that value → verify → repeat.

### 9. Assumed Taint Was Blocking Pods — Real Cause Was Insufficient CPU (Workloads Q3)
Pods were Pending. I added tolerations assuming the taint was the blocker. `kubectl describe pod` events said `2 Insufficient cpu` — each pod requested 2000m CPU on nodes with ~1650m free. Always read the scheduler event BEFORE choosing a fix.

### 10. Put Secret Value in ConfigMap — Grader Checks secretKeyRef Target (Workloads Q6)
Deployment used `secretKeyRef` for `API_TOKEN` but I created the value in a ConfigMap. Pod ran, but exam grader checks that `secretKeyRef` points to a Secret and `configMapKeyRef` points to a ConfigMap.

### 11. Named Sidecar Container Wrong — Grader Checks Exact Names (Workloads Q9)
Task asked for `log-sidecar`, I named it `sidecar`. Everything else was correct but `kubectl logs -c log-sidecar` failed. Copy the exact resource/container name from the question verbatim.

### 12. Container Name ≠ Resource Name — Recurring Pattern (Workloads Q11, Q12)
In Q11, task asked for container `processor` but I named it `data-processor` (same as the Job name). In Q12, task asked for container `backup` but I named it `db-backup` (same as the CronJob name). `kubectl create job/cronjob` defaults the container name to the resource name — always check and rename if the question specifies a different container name.

### 13. YAML Colon Trap — `- from` vs `- from:` (S&N Q5)
NetworkPolicy YAML had `- from` without a colon. YAML treats `from` as a scalar, so the next line's `- namespaceSelector:` becomes invalid. Always put a colon after mapping keys.

### 14. Service Named Wrong 3 Times (S&N Q7)
Task asked for `httpd-svc`. Created `web-services`, then `web-service`, then finally `httpd-svc`. `kubectl expose` defaults service name to deployment name — use `--name=httpd-svc` flag.

### 15. HTTPRoute Name Typo (S&N Q11)
Task asked for `shop-route`, created `stop-route`. Simple typo — the 5th naming error across all drills.

### 16. Over-edited CoreDNS Corefile (S&N Q17)
Removed `forward . /etc/resolv.conf` while fixing an invalid plugin line. Should only remove the broken line. Use `kubectl edit` and search for the error — don't export and rewrite the whole file.

### 17. kubelet Restarted but Not Enabled (Troubleshooting Q1)
Used `systemctl restart kubelet` but forgot `systemctl enable kubelet`. Fix won't persist across reboot. Use `systemctl enable --now kubelet` — one command for both start and persist.

### 18. Wrong Filename — high-memory-node.txt vs high-mem-node.txt (Troubleshooting Q5)
Wrote answer to `high-memory-node.txt` instead of the required `high-mem-node.txt`. This is the 6th naming error across all drills. **Copy-paste filenames from the question — never type from memory.**

### 19. Wrote All Log Lines Instead of Last Line Only (Troubleshooting Q7)
Task said "write the last line" but wrote all 4 lines to the file. Use `| tail -1` or `--tail=1` to extract exactly what's asked. Read task requirements carefully.

### 20. Missing `kubeadm upgrade node` on Worker — 3 Attempts (Cluster Arch Q8)
Worker upgrade procedure omitted `kubeadm upgrade node` and kubeadm package upgrade step. Worker uses `kubeadm upgrade node`, NOT `kubeadm upgrade apply`. Took 3 attempts to get the complete sequence right.

### 21. etcd Restore — Edited Manifest While etcd Running (Cluster Arch Q10)
Updated etcd.yaml `--data-dir` and `hostPath` while etcd was still running. etcd restarted and overwrote the restored data with a fresh empty cluster (202 keys vs 1527). Fix: move manifest out FIRST → restore → edit → move back.

### 22. Forgot `--kubeconfig=` Flag on kubectl config Commands (Cluster Arch Q11)
Ran `kubectl config set-credentials` and `set-context` without `--kubeconfig=<path>`. Credentials went to default `~/.kube/config` instead of the target file. Every `kubectl config` command targeting a separate file needs `--kubeconfig=<path>`.

### 23. Wrong CNI Config File and CRI Socket (Cluster Arch Q19)
Wrote `calico-kubeconfig` (helper file) instead of `10-calico.conflist` (actual CNI config). Wrote `/var/run/nri/nri.sock` (NRI socket) instead of CRI socket. CNI config = `.conflist` file. CRI socket = node annotation `kubeadm.alpha.kubernetes.io/cri-socket`.

---

## Gotchas to Remember (From Practice + Candidate Reports)

### Networking
| Gotcha | Rule |
|--------|------|
| NetworkPolicy `policyTypes: [Egress]` breaks DNS | Only add Egress when the question asks for it |
| NetworkPolicy AND vs OR | Two entries in `from:[]` = OR. Keys in same entry = AND |
| `kubectl expose` is fastest for Services | Always use `--restart=Never` for test pods |
| Cross-namespace DNS needs `<svc>.<ns>` | Same-namespace uses just `<svc>` due to search domains |
| kube-dns service selector = `k8s-app: kube-dns` | Wrong selector = empty endpoints = DNS blackhole |
| `forward . /etc/resolv.conf` = external DNS only | Changing it doesn't break internal `cluster.local` resolution |
| `kubernetes cluster.local` = internal DNS | Changing `cluster.local` breaks ALL internal service resolution |

### Storage
| Gotcha | Rule |
|--------|------|
| PV/PVC storageClassName, accessModes are immutable | Must delete and recreate to change |
| PVC Pending with WaitForFirstConsumer is normal | Deploy a pod that uses the PVC to trigger binding |
| `storageclass.kubernetes.io/is-default-class: "true"` | Only ONE StorageClass should be default — unset old one first |
| No `kubectl create storageclass` | Must write YAML manually |

### Scheduling
| Gotcha | Rule |
|--------|------|
| nodeSelector evaluates before tolerations | Label the node first, then worry about taints |
| `kubectl taint nodes <node> key-` | Trailing `-` removes the taint |
| control-plane taint | `node-role.kubernetes.io/control-plane:NoSchedule` — always in error messages, ignore it |

### Control Plane
| Gotcha | Rule |
|--------|------|
| etcd liveness probe targets `127.0.0.1:2381` | `--listen-metrics-urls` MUST include `http://127.0.0.1:2381` |
| Static pod manifests in `/etc/kubernetes/manifests/` | kubelet watches this directory — edit file, wait ~30s for pod recreation |
| kubelet config at `/var/lib/kubelet/config.yaml` | After editing: `systemctl daemon-reload && systemctl restart kubelet` |
| Copying kubelet config between nodes doesn't work | Config contains node-specific fields (hostname, IP) |

### ConfigMaps & Secrets
| Gotcha | Rule |
|--------|------|
| ConfigMap changes don't auto-propagate to pods | Must `kubectl rollout restart` the Deployment after editing a mounted ConfigMap |
| `configMapKeyRef` vs `envFrom` | Use individual `configMapKeyRef` entries when exam asks for specific env var names — graders are picky |
| `secretKeyRef` requires a Secret | Don't put secret values in a ConfigMap just because it works |

### HPA / Autoscaling
| Gotcha | Rule |
|--------|------|
| HPA shows `<unknown>` CPU target | Pods are missing CPU resource requests — HPA can't calculate percentage without a denominator |
| `kubectl autoscale` can't set behavior policies | For `stabilizationWindowSeconds`, write `autoscaling/v2` YAML directly |

### Sidecar Pattern
| Gotcha | Rule |
|--------|------|
| Sidecar shares volume with main container | Both containers mount the same `emptyDir` at the same path |
| Exact container name matters | Copy verbatim from the question — grader checks exact names |

### NetworkPolicy (S&N Drill)
| Gotcha | Rule |
|--------|------|
| NP ports match **container port**, not Service port | Service translates 6379→80, but NP must say `port: 80` |
| Default-deny = `podSelector: {}` + `policyTypes: [Ingress]` | Empty podSelector matches ALL pods |
| `namespaceSelector` needs namespace labels | Label the namespace first |
| YAML colon on mapping keys | `- from:` NOT `- from` — missing colon = parse error |

### Service Types (S&N Drill)
| Gotcha | Rule |
|--------|------|
| `kubectl expose` defaults name to deployment name | Use `--name=` flag for custom names |
| `kubectl expose --type=NodePort` can't set nodePort | Need YAML for specific port |
| No endpoints = selector mismatch | Compare pod labels with svc selector |

### Gateway API (S&N Drill)
| Gotcha | Rule |
|--------|------|
| `parentRefs.name` must match exact Gateway name | Typo = route doesn't attach |
| `hostnames` must match Gateway listener hostname | Mismatched hostname = route ignored |
| `backendRefs` must match exact Service name and port | Port = Service port, not container port |

### Ingress (S&N Drill)
| Gotcha | Rule |
|--------|------|
| `ingressClassName` must match available IngressClass | `kubectl get ingressclass` to check |
| Test with `curl -H "Host: hostname" http://<ingress-IP>/` | Fake hostnames don't resolve via DNS |
| TLS Secret: `kubectl create secret tls` | Fastest way to create TLS secrets |

### CoreDNS (S&N Drill)
| Gotcha | Rule |
|--------|------|
| `kubectl edit configmap coredns -n kube-system` | Fastest fix — don't export→edit→apply |
| `hosts` plugin needs `fallthrough` | Without it, non-matching queries return NXDOMAIN |
| Only remove the broken line in Corefile | Don't remove `forward` plugin unless it's the problem |

### Static Pod Troubleshooting (Troubleshooting Drill)
| Gotcha | Rule |
|--------|------|
| `crictl ps -a` — the `-a` flag | Without it you only see running containers, not crashed ones |
| `crictl logs <container-id>` | Shows the exact error — no guessing needed |
| After editing manifest, just wait | kubelet auto-restarts static pods — no `systemctl restart` needed |
| `journalctl -u kubelet` | Fallback when crictl doesn't give enough info |

### Monitoring & Logs (Troubleshooting Drill)
| Gotcha | Rule |
|--------|------|
| `kubectl top pods -A --sort-by=cpu` | `-A` is critical — don't miss pods in other namespaces |
| `--no-headers \| head -1 \| awk '{print $2}'` | One-liner to extract just the pod name to file |
| `kubectl logs deploy/<name>` | Skip finding pod name — works for any deployment |
| `kubectl logs <pod> -p` | `-p` is short for `--previous` — get crashed instance logs |
| `kubectl logs <pod> -c <container>` | Required for multi-container pods |
| `--tail=N` vs `\| tail -N` | `--tail` is faster on pods with huge logs |
| CrashLoopBackOff + missing file | Remove the bad flag — don't create the missing file |

### Services & NetworkPolicy (Troubleshooting Drill)
| Gotcha | Rule |
|--------|------|
| `kubectl get endpoints` | Fastest check — no endpoints = selector or pod issue |
| IP works but name fails | Always a DNS problem — check NetworkPolicy DNS egress |
| DNS egress: port 53 UDP **and** TCP | Both protocols needed — UDP alone is not enough |
| `namespaceSelector: {}` for DNS | CoreDNS is in kube-system — needs cross-namespace egress |
| `systemctl enable --now kubelet` | One command to start AND persist across reboots |

### kubeadm Upgrade (Cluster Arch Drill)
| Gotcha | Rule |
|--------|------|
| Drain comes AFTER `kubeadm upgrade apply/node` | Official docs: upgrade kubeadm → apply/node → THEN drain → kubelet pkg |
| Worker uses `kubeadm upgrade node` not `apply` | `apply` is only for first control plane node |
| `apt-mark unhold/hold` around every package install | Forget unhold = install blocked silently |
| Upgrade kubeadm package BEFORE running upgrade command | kubeadm binary must match target version |

### etcd Backup & Restore (Cluster Arch Drill)
| Gotcha | Rule |
|--------|------|
| Find cert paths: `grep -E "cert-file\|key-file\|trusted-ca" etcd.yaml` | Don't read full manifest — grep is 10x faster |
| `ETCDCTL_API=3` required for snapshot commands | Without it, etcdctl uses v2 API |
| Restore: move manifest out FIRST | Editing manifest in-place = etcd overwrites restored data |
| Restore creates NEW cluster ID | Apiserver may need restart after restore |
| `etcdutl` for restore (not `etcdctl`) | `etcdctl snapshot restore` deprecated in newer versions |

### Kubeconfig & Certificates (Cluster Arch Drill)
| Gotcha | Rule |
|--------|------|
| `--kubeconfig=<path>` on EVERY kubectl config command | Without it, writes to default `~/.kube/config` |
| Forbidden ≠ Unauthorized | Forbidden = auth worked, no RBAC. Unauthorized = bad creds |
| CSR needs `signerName: kubernetes.io/kube-apiserver-client` | Missing = CSR rejected |
| CSR `request:` field must be base64-encoded | `cat user.csr \| base64 \| tr -d '\n'` |
| `openssl x509 -enddate -noout` for expiry | Most common cert inspection on exam |

### CNI / Container Runtime (Cluster Arch Drill)
| Gotcha | Rule |
|--------|------|
| CNI config = `.conflist` or `.conf` file in `/etc/cni/net.d/` | NOT `calico-kubeconfig` — that's a helper |
| CRI socket from node annotation | `kubeadm.alpha.kubernetes.io/cri-socket` |
| Runtime version from node info | `.status.nodeInfo.containerRuntimeVersion` |
| NotReady + "CNI plugin not initialized" | Check `/etc/cni/net.d/` — config likely missing |

### CRDs (Cluster Arch Drill)
| Gotcha | Rule |
|--------|------|
| CRD name = `<plural>.<group>` | Must match exactly |
| Minimum schema: `openAPIV3Schema: type: object` | Without schema, CRD creation is rejected |
| Deleting CRD cascade-deletes ALL CRs | API endpoint itself ceases to exist |
| `kubectl get crd --no-headers \| wc -l` | Fast count for any resource type |

### General Exam
| Gotcha | Rule |
|--------|------|
| `kubectl config use-context` on EVERY question | Each question may use a different cluster |
| Always check required namespace | Resources land in `default` if you forget `-n <ns>` |
| 7 min max per question | Flag hard ones, come back after easy wins |
| `Ctrl+Shift+C/V` for copy-paste | NOT `Ctrl+C/V` — wastes time if you fumble it |
| `--dry-run=client -o yaml` | Fastest way to generate YAML templates |
| Verify every answer before moving on | `kubectl get`, `kubectl auth can-i`, `wget`, `kubectl exec` |

---

## Pre-Exam Checklist (Review Night Before)

1. Re-read this gotchas doc
2. Practice `kubectl create` imperative commands for all resource types
3. Verify browser bookmarks are set (kubectl cheat sheet, kubeadm upgrade, etcd backup, NetworkPolicy, StorageClass)
4. Practice `Ctrl+Shift+C/V` copy-paste
5. Practice `kubectl config use-context` switching
6. Sleep 7-8 hours
7. Start PSI check-in 30 minutes early
