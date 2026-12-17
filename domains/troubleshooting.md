# Troubleshooting (30%)

The heaviest domain on the CKA exam. Candidates consistently report this as the most challenging section — mastering `kubectl describe`, `kubectl logs`, and systematic diagnosis is essential.

---

## Troubleshoot clusters and nodes

### Exam-Allowed Docs

- [Debug Clusters](https://kubernetes.io/docs/tasks/debug/debug-cluster/)
- [Debug Running Pods](https://kubernetes.io/docs/tasks/debug/debug-cluster/debug-running-pods/)
- [Troubleshooting kubeadm](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/troubleshooting-kubeadm/)
- [crictl Debugging](https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/)

### Learning Resources

- [Killercoda — CKA Scenarios](https://killercoda.com/killer-shell-cka)
- [My CKA Exam-Day Experience – DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)

### Exam Tips

- **Node NotReady** is heavily tested. Know the flow: `kubectl get nodes` → `kubectl describe node <name>` → check kubelet status with `systemctl status kubelet` → check logs with `journalctl -u kubelet`.
- If kubelet is down: `systemctl start kubelet && systemctl enable kubelet`.
- Check kubelet config at `/var/lib/kubelet/config.yaml` and certificates at `/var/lib/kubelet/pki/`.
- Use `crictl ps` and `crictl logs` to inspect containers when kubectl is unavailable.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Node worker01 is NotReady — investigate and fix."** Most-reported CKA task. Causes: kubelet stopped, wrong flag in `/var/lib/kubelet/kubeadm-flags.env`, bad cert path. (Frequently reported — Reddit, DEV.to, multiple blogs)
- **"Drain worker02, ignore DaemonSets, mark unschedulable. After maintenance, uncordon."** (Multiple reports)
- **"Fix kubelet — wrong flag in config file or commented-out apiVersion."** (Reported by @dilancs, Medium 2025)

### Readiness Gate

You are ready to move on when you can:
- [ ] Fix a NotReady node end-to-end (kubelet stopped + bad config) in under 5 minutes without docs
- [ ] Run `systemctl status kubelet` → `journalctl -u kubelet` → identify error → fix → restart from muscle memory
- [ ] Drain and uncordon a node with correct flags (`--ignore-daemonsets --delete-emptydir-data`) from memory

## Troubleshoot cluster components

### Exam-Allowed Docs

- [Debug Clusters](https://kubernetes.io/docs/tasks/debug/debug-cluster/)
- [kubectl describe Reference](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_describe/)
- [Static Pod Manifests](https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/)
- [PKI Certificates and Requirements](https://kubernetes.io/docs/setup/best-practices/certificates/)
- [kubeadm certs](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-certs/)

### Learning Resources

- [CKA Exercises — GitHub](https://github.com/chadmcrowell/CKA-Exercises) — Overconfidence trap and time management under pressure
- [CKA Certified Kubernetes Administrator Guide – GitHub](https://github.com/theplatformlab/CKA-Certified-Kubernetes-Administrator)

### Exam Tips

- Control plane components (etcd, kube-apiserver, kube-scheduler, kube-controller-manager) run as static pods in `/etc/kubernetes/manifests/`. A broken manifest = component won't start.
- Common scenario: a typo in a static pod manifest. Check with `kubectl -n kube-system get pods` → find CrashLoopBackOff → `kubectl -n kube-system logs <pod>` → fix the YAML in `/etc/kubernetes/manifests/`.
- etcd issues: check `etcd` pod logs, verify cert paths (`--cert-file`, `--key-file`, `--trusted-ca-file`) match files in `/etc/kubernetes/pki/etcd/`.
- kube-proxy runs as a DaemonSet. If networking is broken cluster-wide, check `kubectl -n kube-system get ds kube-proxy`.
- **Expired certificates** are a common scenario. Check with `kubeadm certs check-expiration`. Renew with `kubeadm certs renew all` followed by restarting control plane static pods.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"kube-scheduler is not running — fix it."** Bad image name or invalid flag in `/etc/kubernetes/manifests/kube-scheduler.yaml`. (Multiple reports)
- **"Fix bad flag at bottom of kube-apiserver.yaml."** Diagnosed via `crictl ps -a` then `crictl logs <id>`. (Kevin Morris, corroborated by @dilancs)
- **"Fix bad etcd endpoint or cert path in apiserver manifest."** Apiserver shows "connection refused". (Multiple reports)

### Readiness Gate

You are ready to move on when you can:
- [ ] Given a broken control plane component, identify WHICH component and WHAT's wrong within 3 minutes using `crictl` + `journalctl` alone
- [ ] Know all 4 static pod manifest files in `/etc/kubernetes/manifests/` from memory
- [ ] Distinguish between YAML parse errors (no container spawns → check kubelet logs) vs runtime errors (container crashes → check `crictl logs`)

## Monitor cluster and application resource usage

### Exam-Allowed Docs

- [Resource Usage Monitoring](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-usage-monitoring/)
- [kubectl top Reference](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_top/)
- [Managing Resources for Containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)

### Learning Resources

- [Kubernetes Operations Runbook – GitHub](https://github.com/sv222/k8s-operations-runbook) — 150 Q&A on cluster administration

### Exam Tips

- `kubectl top nodes` and `kubectl top pods` require the Metrics Server to be running. The exam environment usually has it installed.
- Know how to sort: `kubectl top pods --sort-by=memory` or `--sort-by=cpu`.
- To find the pod using the most CPU in a namespace: `kubectl top pods -n <ns> --sort-by=cpu | head -2`.
- Understand resource requests vs limits and how they affect scheduling and OOMKill behavior.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Find the pod consuming the most memory across all namespaces. Write its name to `/opt/high-mem-pod.txt`."** (techiescamp guide, confirmed in Reddit threads)
- **"Find top 3 CPU-consuming pods."** One-liner: `kubectl top pods -A --sort-by=cpu --no-headers | head -3`. (Multiple reports)

### Readiness Gate

You are ready to move on when you can:
- [ ] Write the `kubectl top pods -A --sort-by=cpu` + file redirect command from memory in under 30 seconds
- [ ] Know that `kubectl top` requires metrics-server to be running

## Manage and evaluate container output streams

### Exam-Allowed Docs

- [Logging Architecture](https://kubernetes.io/docs/concepts/cluster-administration/logging/)
- [kubectl logs Reference](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/)
- [Determine Reason for Pod Failure](https://kubernetes.io/docs/tasks/debug/debug-application/determine-reason-pod-failure/)
- [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

### Learning Resources

- [CKA Exercises — GitHub](https://github.com/chadmcrowell/CKA-Exercises)

### Exam Tips

- Master `kubectl logs` flags: `-f` (follow), `--previous` (crashed container logs), `-c <container>` (multi-container pods), `--since=1h`.
- For CrashLoopBackOff: `kubectl logs <pod> --previous` shows why the last container died.
- Multi-container pods: you MUST specify `-c <container-name>` or the command fails.
- `terminationMessagePath` and `terminationMessagePolicy` control what appears in `kubectl describe pod` under "Last State" — the docs page on determining pod failure reason covers this.
- Redirect logs to a file when asked: `kubectl logs <pod> > /opt/logs/output.log`.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Pod multi-app has containers app and sidecar. Get last 100 lines of app container logs including previous restart."** `kubectl logs multi-app -c app --previous --tail=100`. (techiescamp Q32)
- **"Pod in CrashLoopBackOff — identify why from logs and fix."** Check exit codes: 1=app error, 137=OOMKilled. (Universally reported)
- **"Debug a distroless pod using ephemeral container."** `kubectl debug -it <pod> --image=busybox --target=<container>`. (Multiple reports)

### Readiness Gate

You are ready to move on when you can:
- [ ] Given a CrashLoopBackOff pod, extract previous logs, identify the exit code, and state the root cause within 2 minutes
- [ ] Use `-c <container>`, `--previous`, `--tail=N` flags from memory
- [ ] Launch an ephemeral debug container with `kubectl debug` without looking at docs

## Troubleshoot services and networking

### Exam-Allowed Docs

- [Debug Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [Debug Applications](https://kubernetes.io/docs/tasks/debug/debug-application/)
- [Debugging DNS Resolution](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/)

### Learning Resources

- [Killercoda — CKA Scenarios](https://killercoda.com/killer-shell-cka)
- [My CKA Exam-Day Experience – DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3) — "Services and networking tasks tripped me up early"

### Exam Tips

- Service debugging flow: `kubectl get svc` → check selector matches pod labels → `kubectl get endpoints <svc>` → if endpoints empty, selector is wrong.
- DNS debugging: spin up a `dnsutils` pod (`kubectl run tmp --image=busybox:1.28 --rm -it -- nslookup <svc>.<ns>.svc.cluster.local`). Check CoreDNS pods are running: `kubectl -n kube-system get pods -l k8s-app=kube-dns`.
- Common gotcha: Service `targetPort` doesn't match the container's actual listening port.
- kube-proxy issues affect all services. Check its ConfigMap: `kubectl -n kube-system get cm kube-proxy -o yaml`.
- NetworkPolicy can silently block traffic. If a pod can't reach a service, check `kubectl get netpol -n <ns>`.


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Service backend-svc has no endpoints. Pods running but traffic not reaching them. Fix."** Selector/label mismatch. (Multiple candidates)
- **"Pod cannot resolve my-service.production.svc.cluster.local — diagnose."** CoreDNS issue. (techiescamp Q22)
- **"Pod stuck in Pending — investigate and fix."** Check taints, affinity, resources, PVC bindings. (Universally reported)
- **"Fix ImagePullBackOff — correct the image reference."** (Universally reported)

### Readiness Gate

You are ready to move on when you can:
- [ ] Given a Service with no endpoints, identify and fix the selector mismatch in under 3 minutes
- [ ] Debug DNS: verify CoreDNS pods → `nslookup` from debug pod → check ConfigMap
- [ ] Recognize Pending (scheduling), ImagePullBackOff (image), CrashLoopBackOff (app) at a glance
