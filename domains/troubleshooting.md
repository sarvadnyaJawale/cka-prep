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

- [CKA Exam Difficulty 2026 – passitexams.com](https://passitexams.com/articles/cka-exam-difficulty/) — Troubleshooting described as "the King of the CKA"
- [My CKA Exam-Day Experience – DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)

### Exam Tips

- **Node NotReady** is heavily tested. Know the flow: `kubectl get nodes` → `kubectl describe node <name>` → check kubelet status with `systemctl status kubelet` → check logs with `journalctl -u kubelet`.
- If kubelet is down: `systemctl start kubelet && systemctl enable kubelet`.
- Check kubelet config at `/var/lib/kubelet/config.yaml` and certificates at `/var/lib/kubelet/pki/`.
- Use `crictl ps` and `crictl logs` to inspect containers when kubectl is unavailable.

---

## Troubleshoot cluster components

### Exam-Allowed Docs

- [Debug Clusters](https://kubernetes.io/docs/tasks/debug/debug-cluster/)
- [kubectl describe Reference](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_describe/)
- [Static Pod Manifests](https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/)
- [PKI Certificates and Requirements](https://kubernetes.io/docs/setup/best-practices/certificates/)
- [kubeadm certs](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-certs/)

### Learning Resources

- [CKA 2025 Isn't Harder — 3-Attempt Story](https://aws.plainenglish.io/cka-2025-isnt-harder-here-s-my-3-attempt-story-to-prove-it-44a0a04757b3) — Overconfidence trap and time management under pressure
- [CKA Certified Kubernetes Administrator Guide – GitHub](https://github.com/theplatformlab/CKA-Certified-Kubernetes-Administrator)

### Exam Tips

- Control plane components (etcd, kube-apiserver, kube-scheduler, kube-controller-manager) run as static pods in `/etc/kubernetes/manifests/`. A broken manifest = component won't start.
- Common scenario: a typo in a static pod manifest. Check with `kubectl -n kube-system get pods` → find CrashLoopBackOff → `kubectl -n kube-system logs <pod>` → fix the YAML in `/etc/kubernetes/manifests/`.
- etcd issues: check `etcd` pod logs, verify cert paths (`--cert-file`, `--key-file`, `--trusted-ca-file`) match files in `/etc/kubernetes/pki/etcd/`.
- kube-proxy runs as a DaemonSet. If networking is broken cluster-wide, check `kubectl -n kube-system get ds kube-proxy`.
- **Expired certificates** are a common scenario. Check with `kubeadm certs check-expiration`. Renew with `kubeadm certs renew all` followed by restarting control plane static pods.

---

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

## Manage and evaluate container output streams

### Exam-Allowed Docs

- [Logging Architecture](https://kubernetes.io/docs/concepts/cluster-administration/logging/)
- [kubectl logs Reference](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/)
- [Determine Reason for Pod Failure](https://kubernetes.io/docs/tasks/debug/debug-application/determine-reason-pod-failure/)
- [Debug Pods](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)

### Learning Resources

- [CKA Practice Test 2026 – ckaexam.com](https://ckaexam.com/)

### Exam Tips

- Master `kubectl logs` flags: `-f` (follow), `--previous` (crashed container logs), `-c <container>` (multi-container pods), `--since=1h`.
- For CrashLoopBackOff: `kubectl logs <pod> --previous` shows why the last container died.
- Multi-container pods: you MUST specify `-c <container-name>` or the command fails.
- `terminationMessagePath` and `terminationMessagePolicy` control what appears in `kubectl describe pod` under "Last State" — the docs page on determining pod failure reason covers this.
- Redirect logs to a file when asked: `kubectl logs <pod> > /opt/logs/output.log`.

---

## Troubleshoot services and networking

### Exam-Allowed Docs

- [Debug Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [Debug Applications](https://kubernetes.io/docs/tasks/debug/debug-application/)
- [Debugging DNS Resolution](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/)

### Learning Resources

- [My CKA Exam-Day Experience – DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3) — "Services and networking tasks tripped me up early"
- [CKA Exam Difficulty 2026 – passitexams.com](https://passitexams.com/articles/cka-exam-difficulty/)

### Exam Tips

- Service debugging flow: `kubectl get svc` → check selector matches pod labels → `kubectl get endpoints <svc>` → if endpoints empty, selector is wrong.
- DNS debugging: spin up a `dnsutils` pod (`kubectl run tmp --image=busybox:1.28 --rm -it -- nslookup <svc>.<ns>.svc.cluster.local`). Check CoreDNS pods are running: `kubectl -n kube-system get pods -l k8s-app=kube-dns`.
- Common gotcha: Service `targetPort` doesn't match the container's actual listening port.
- kube-proxy issues affect all services. Check its ConfigMap: `kubectl -n kube-system get cm kube-proxy -o yaml`.
- NetworkPolicy can silently block traffic. If a pod can't reach a service, check `kubectl get netpol -n <ns>`.
