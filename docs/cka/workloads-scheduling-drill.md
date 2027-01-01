# CKA Workloads & Scheduling — Practice Drill Reference (Q1-Q15) COMPLETE

**Domain weight:** 15% | **Exam date:** Jan 2, 2027
**Lab:** 3-node kubeadm cluster (cp1, worker1, worker2) on Multipass, Kubernetes v1.31.14

---

## Drill Summary

| Q | Topic | Sub-topic | Result | Mistakes | PYQ Source |
|---|-------|-----------|--------|----------|------------|
| Q1 | Rolling Update | Deployments | PASS | None | Candidate reports 2025-2026 |
| Q2 | Rollback | Deployments | PASS | None | dilancs 2025, shoeb.off 2026 |
| Q3 | Pods Stuck Pending | Deployments | PASS | Assumed taint was the cause; real issue was CPU | techiescamp, PrepPool |
| Q4 | ConfigMap TLS Update | ConfigMaps/Secrets | PASS | None | dilancs 2025, shoeb.off 2026, TCS_CKA_2026 |
| Q5 | ConfigMap as Env Var | ConfigMaps/Secrets | PASS | None | Practice platform standard |
| Q6 | Missing ConfigMap/Secret | ConfigMaps/Secrets | PASS | Put API_TOKEN in ConfigMap instead of Secret | Candidate reports 2025-2026 |
| Q7 | HPA Creation | Autoscaling | PASS | None | techiescamp, Certometrics |
| Q8 | HPA Troubleshooting | Autoscaling | PASS | None | techiescamp, PrepPool |
| Q9 | Sidecar Container | Sidecar Pattern | PASS (2nd try) | Named container `sidecar` instead of `log-sidecar` | shoeb.off 2026, dilancs 2025 |
| Q10 | DaemonSet on All Nodes | Self-healing | PASS | None (image tag was setup error) | techiescamp, KodeKloud |
| Q11 | Job with Completions | Self-healing | PASS | Minor: container name `data-processor` instead of `processor` | Nov 2026 candidate, techiescamp |
| Q12 | CronJob with History Limits | Self-healing | PASS | Minor: container name `db-backup` instead of `backup` | Nov 2026 candidate, KodeKloud |
| Q13 | nodeAffinity | Pod scheduling | PASS | None | Pass4Success, Neto 2026 |
| Q14 | Taints + Tolerations + Affinity | Pod scheduling | PASS | None | dilancs 2025, Pass4Success |
| Q15 | Node Drain & Uncordon | Pod scheduling | PASS | None | shoeb.off 2026, dilancs 2025 |

---

## Mistakes Made & Lessons Learned

### 1. Assumed Tolerations Were Blocking Pods — Real Cause Was CPU (Q3)

**What happened:** All 3 frontend pods were Pending. I added tolerations for `env=production:NoSchedule` thinking the taint was blocking scheduling. Pods stayed Pending.

**Root cause:** `kubectl describe pod` events said `2 Insufficient cpu` — each pod requested 2000m CPU but nodes only had ~1650m free on 2-CPU nodes.

**Fix:** Reduced CPU request from `2000m` to `100m`. The toleration was also needed (leftover taint from scenario 23) but wasn't the primary blocker.

**Lesson:** Always read `kubectl describe pod` scheduler events BEFORE choosing a fix. The event message tells you exactly what's wrong: `Insufficient cpu`, `untolerated taint`, `no matching node`, etc.

```bash
# The diagnostic command that tells you everything
kubectl describe pod <pod-name> | grep -A5 Events
```

### 2. Put Secret Value in ConfigMap Instead of Secret (Q6)

**What happened:** Deployment referenced `secretKeyRef` for `API_TOKEN`, but I created the value in a ConfigMap instead of a Secret. The pod ran because I also created a Secret (both resources existed), but the exam grader checks the distinction.

**Lesson:** When a Deployment spec says `secretKeyRef`, the value MUST come from a Secret object. When it says `configMapKeyRef`, from a ConfigMap. Don't mix them up under time pressure.

```yaml
# secretKeyRef = must be a Secret
- name: API_TOKEN
  valueFrom:
    secretKeyRef:
      name: metrics-secret  # This is a Secret, not a ConfigMap
      key: token

# configMapKeyRef = must be a ConfigMap
- name: ENDPOINT
  valueFrom:
    configMapKeyRef:
      name: metrics-config  # This is a ConfigMap
      key: ENDPOINT
```

### 3. Named Sidecar Container Wrong — Grader Checks Exact Name (Q9)

**What happened:** Task asked for a sidecar named `log-sidecar`. I named it `sidecar`. Everything else was correct (image, command, volume mount), but `kubectl logs -c log-sidecar` returned `error: container log-sidecar is not valid`.

**Fix:** `kubectl edit deploy log-app` and renamed container from `sidecar` to `log-sidecar`.

**Lesson:** Copy the exact resource/container name from the exam question. The automated grader checks names verbatim. This applies to all named resources: containers, volumes, ConfigMaps, Secrets, namespaces.

### 4. Container Name ≠ Resource Name — Recurring Pattern (Q11, Q12)

**What happened:** In Q11, task asked for container `processor` but I named it `data-processor` (same as the Job name). In Q12, task asked for container `backup` but I named it `db-backup` (same as the CronJob name). Combined with Q9's `sidecar` vs `log-sidecar`, this is 3 occurrences of the same mistake.

**Lesson:** The resource name (Job/CronJob/Deployment) and the container name are independent fields. Read them separately from the question. `kubectl create job` defaults the container name to the job name — always check and rename if the question specifies a different container name.

---

## Key Gotchas from This Drill

### ConfigMaps & Secrets

| Gotcha | Rule |
|--------|------|
| ConfigMap changes don't auto-propagate | Must `kubectl rollout restart` the Deployment after editing a mounted ConfigMap |
| `configMapKeyRef` vs `envFrom` | Use individual `configMapKeyRef` entries when exam asks for specific env var names — graders are picky |
| `secretKeyRef` requires a Secret | Don't put secret values in a ConfigMap just because it works |

### HPA / Autoscaling

| Gotcha | Rule |
|--------|------|
| HPA shows `<unknown>` CPU target | Pods are missing CPU resource requests — HPA can't calculate percentage without a denominator |
| `kubectl autoscale` can't set behavior policies | For `stabilizationWindowSeconds` or custom scale-down rules, write `autoscaling/v2` YAML directly |
| HPA needs metrics-server | On kubeadm clusters, install metrics-server and patch with `--kubelet-insecure-tls` |

### Sidecar Pattern

| Gotcha | Rule |
|--------|------|
| Sidecar shares volume with main container | Both containers mount the same `emptyDir` volume at the same path |
| Sidecar streams logs via `tail -f` | Command: `tail -f /var/log/app/app.log` to stdout |
| Exact container name matters | Copy verbatim from the question |

### DaemonSet
| Gotcha | Rule |
|--------|------|
| DaemonSet on control plane needs toleration | Add toleration for `node-role.kubernetes.io/control-plane:NoSchedule` |
| DaemonSet runs one pod per node | DESIRED count = number of matching nodes |

### Job / CronJob
| Gotcha | Rule |
|--------|------|
| `completions` vs `parallelism` | `completions` = total pods to finish, `parallelism` = how many run at once |
| `backoffLimit` | Number of retries before marking Job as failed |
| CronJob history limits | `successfulJobsHistoryLimit` and `failedJobsHistoryLimit` control retained Job records |
| `kubectl create job/cronjob` defaults container name to resource name | Always check and rename if question specifies a different container name |

### Node Drain / Maintenance
| Gotcha | Rule |
|--------|------|
| `kubectl drain` needs `--ignore-daemonsets` | DaemonSet pods can't be evicted; this flag skips them |
| `--delete-emptydir-data` | Required if any pods use emptyDir volumes |
| Pods don't move back after uncordon | Only NEW pods will schedule on the uncordoned node |
| `kubectl uncordon` makes node schedulable again | Removes the `SchedulingDisabled` status |

### Scheduling / Resource Requests

| Gotcha | Rule |
|--------|------|
| Read scheduler events first | `kubectl describe pod` tells you the exact cause of Pending |
| `Insufficient cpu` is not a taint issue | These are different problems with different fixes |
| Leftover taints persist across questions | Clean up taints from earlier scenarios: `kubectl taint nodes <node> key-` |

---

## Question Details

### Q1: Deployment Rolling Update

**Task:** Create `webapp` Deployment (3 replicas, nginx:1.24) in `web` namespace, then rolling update to nginx:1.25.

**Verification:** 3/3 Ready, rollout history shows revision 2, image is nginx:1.25.

**Key commands:**
```bash
kubectl create deploy webapp --image=nginx:1.24 --replicas=3 -n web
kubectl set image deploy/webapp nginx=nginx:1.25 -n web
kubectl rollout status deploy/webapp -n web
kubectl rollout history deploy/webapp -n web
```

### Q2: Deployment Rollback

**Task:** `api-server` Deployment broken with bad image nginx:9.99.99. Recover it.

**Verification:** 3/3 Ready after `kubectl rollout undo`, image restored to nginx:1.24, revision 3 in history.

**Key commands:**
```bash
kubectl rollout undo deploy/api-server -n production
kubectl rollout status deploy/api-server -n production
```

### Q3: Pods Stuck Pending — Resource Requests

**Task:** `frontend` Deployment (3 replicas) all Pending. Diagnose and fix.

**Root cause:** CPU request 2000m exceeded node capacity (~1650m free). Also had leftover taint.

**Key commands:**
```bash
kubectl describe pod <pod> -n production | grep -A5 Events
kubectl edit deploy frontend -n production  # reduce cpu request
kubectl taint nodes worker2 env=production:NoSchedule-  # cleanup
```

### Q4: ConfigMap TLS Update + Rollout Restart

**Task:** NGINX Deployment uses ConfigMap with only TLSv1.3. Add TLSv1.2 support and propagate to running pods.

**Verification:** ConfigMap updated, pods restarted (new creation timestamps), live config inside pod matches.

**Key commands:**
```bash
kubectl edit cm nginx-config -n nginx-static
# Change: ssl_protocols TLSv1.3 -> ssl_protocols TLSv1.2 TLSv1.3
kubectl rollout restart deploy/nginx-web -n nginx-static
kubectl exec <pod> -n nginx-static -- cat /etc/nginx/conf.d/default.conf
```

### Q5: ConfigMap as Environment Variable

**Task:** Create ConfigMap `app-config` with APP_ENV=production, APP_DEBUG=false. Wire into `backend-app` Deployment as env vars using `configMapKeyRef`.

**Verification:** ConfigMap exists, Deployment uses configMapKeyRef, pod env shows correct values.

**Key commands:**
```bash
kubectl create cm app-config --from-literal=APP_ENV=production --from-literal=APP_DEBUG=false -n app-team
kubectl edit deploy backend-app -n app-team
# Add configMapKeyRef entries for each env var
kubectl exec <pod> -n app-team -- env | grep -E "APP_ENV|APP_DEBUG"
```

### Q6: Troubleshoot Missing ConfigMap/Secret

**Task:** `metrics-collector` pod in CreateContainerConfigError. Diagnose and fix.

**Root cause:** Referenced ConfigMap `metrics-config` and Secret `metrics-secret` don't exist.

**Key commands:**
```bash
kubectl describe pod <pod> -n monitoring  # shows "configmap not found"
kubectl create cm metrics-config --from-literal=ENDPOINT=https://metrics.example.com -n monitoring
kubectl create secret generic metrics-secret --from-literal=token=supersecret123 -n monitoring
```

### Q7: HPA Creation with Behavior Policy

**Task:** Create HPA `apache-hpa` targeting `apache-server` with 50% CPU target, 1-4 replicas, 30s downscale stabilization.

**Verification:** HPA active, metrics reporting, behavior policy set.

**Key point:** Must use `autoscaling/v2` YAML because `kubectl autoscale` can't set behavior policies.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: apache-hpa
  namespace: autoscale
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: apache-server
  minReplicas: 1
  maxReplicas: 4
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 50
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 30
```

### Q8: HPA Troubleshooting — Unknown CPU Target

**Task:** HPA shows `cpu: <unknown>/60%` and `ScalingActive: False`. Diagnose and fix.

**Root cause:** Deployment containers had no CPU resource requests. HPA can't compute percentage utilization without a denominator.

**Fix:** Add `resources.requests.cpu: 100m` to the container spec.

**Verification:** HPA now shows `cpu: 0%/60%`, `ScalingActive: True`, `ValidMetricFound`.

### Q9: Sidecar Container (Confirmed PYQ)

**Task:** Add `log-sidecar` container to `log-app` Deployment. Sidecar must mount same volume and stream logs via `tail -f`.

**Key YAML addition:**
```yaml
- name: log-sidecar        # EXACT name from the question!
  image: busybox:1.36
  command: ["/bin/sh", "-c", "tail -f /var/log/app/app.log"]
  volumeMounts:
  - name: log-volume
    mountPath: /var/log/app
```

**Verification:** `kubectl logs <pod> -c log-sidecar` shows streaming app logs.

### Q10: DaemonSet on All Nodes Including Control Plane

**Task:** Create DaemonSet `log-collector` in `kube-logging` namespace with `fluentd:v1.16`, running on ALL nodes including the tainted control plane.

**Key point:** Must add toleration for `node-role.kubernetes.io/control-plane:NoSchedule`.

```yaml
tolerations:
- key: node-role.kubernetes.io/control-plane
  effect: NoSchedule
```

**Verification:** 3 pods, one per node (cp1, worker1, worker2).

### Q11: Job with Completions and Parallelism

**Task:** Create Job `data-processor` in `batch-jobs` namespace. Container `processor`, busybox:1.36. `completions: 4`, `parallelism: 2`, `backoffLimit: 3`.

**Key commands:**
```bash
kubectl create job data-processor --image=busybox:1.36 -n batch-jobs --dry-run=client -o yaml > job.yaml
# Edit: add completions, parallelism, backoffLimit, rename container
```

**Verification:** Job Complete with 4/4 completions, 16s duration (2 batches of 2).

### Q12: CronJob with History Limits

**Task:** Create CronJob `db-backup` in `scheduled-tasks` namespace. Container `backup`, busybox:1.36. Schedule `*/1 * * * *`, `successfulJobsHistoryLimit: 3`, `failedJobsHistoryLimit: 1`.

**Key commands:**
```bash
kubectl create cronjob db-backup --image=busybox:1.36 --schedule="*/1 * * * *" -n scheduled-tasks --dry-run=client -o yaml > cj.yaml
# Edit: add history limits, rename container
```

**Verification:** CronJob active, Jobs completing on schedule.

### Q13: nodeAffinity — Schedule Pod to Specific Node

**Task:** Create Deployment `cache-server` in `scheduling` namespace. Container `redis`, redis:7, 2 replicas. Use `requiredDuringSchedulingIgnoredDuringExecution` nodeAffinity to target nodes with `disk=ssd`.

**Key YAML:**
```yaml
affinity:
  nodeAffinity:
    requiredDuringSchedulingIgnoredDuringExecution:
      nodeSelectorTerms:
      - matchExpressions:
        - key: disk
          operator: In
          values:
          - ssd
```

**Verification:** Both pods on the labeled node only.

### Q14: Taints + Tolerations + nodeAffinity Combined

**Task:** Create Deployment `model-trainer` in `gpu-workloads` namespace. Container `trainer`, nginx:1.24, 2 replicas. Add toleration for `gpu=true:NoSchedule` AND nodeAffinity to pin pods exclusively to the tainted node.

**Key point:** Toleration alone lets the pod go to the tainted node but doesn't prevent it from going elsewhere. Affinity forces it to the target node. Both are needed together.

**Verification:** Both pods on the tainted node only.

### Q15: Node Drain & Maintenance (Confirmed PYQ)

**Task:** Drain `worker1` for maintenance (evict all pods), verify pods moved to `worker2`, then uncordon `worker1`.

**Key commands:**
```bash
kubectl drain worker1 --ignore-daemonsets --delete-emptydir-data
kubectl get nodes  # worker1 shows SchedulingDisabled
kubectl get pods -n maintenance -o wide  # all on worker2
kubectl uncordon worker1
kubectl get nodes  # worker1 back to Ready
```

**Key point:** Pods don't automatically return to worker1 after uncordon. Only new pods will schedule there.

---

## Infrastructure Notes

- **Metrics Server:** Installed from kubernetes-sigs, patched with `--kubelet-insecure-tls` for kubeadm clusters
- **SSH Access:** Multipass VMs lose SSH keys on restart — fix by recreating `/home/ubuntu/.ssh/authorized_keys` with correct ownership (ubuntu:ubuntu, 700/600)
- **Home dir ownership:** VM restarts can reset `/home/ubuntu` ownership to `root:root` — fix with `sudo chown ubuntu:ubuntu /home/ubuntu`
- **Shell redirect gotcha:** `sudo cmd > file` fails because `>` is handled by the current shell as the invoking user, not by sudo. Use `sudo tee` instead.
