# Cluster Architecture, Installation & Configuration (25%)

> **Exam weight:** 25% — the second-heaviest domain after Troubleshooting.
> Candidates consistently report RBAC, kubeadm upgrades, and etcd backup/restore as the most frequently tested topics.

---

## Manage role based access control (RBAC)

### Exam-Allowed Docs

- [Using RBAC Authorization](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [Authorization Overview](https://kubernetes.io/docs/reference/access-authn-authz/authorization/)
- [Certificate Signing Requests](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/)
- [Managing Service Accounts](https://kubernetes.io/docs/reference/access-authn-authz/service-accounts-admin/)
- [Configure Service Accounts for Pods](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/)

### Learning Resources

- [Killercoda — Free CKA Scenarios](https://killercoda.com/)
- [CKA Practice Exercises — GitHub](https://github.com/alijahnas/CKA-practice-exercises)

### Exam Tips

- Practice creating Role, ClusterRole, RoleBinding, and ClusterRoleBinding from scratch with `kubectl create role` and `kubectl create clusterrole`.
- Know how to create a ServiceAccount with specific permissions: `kubectl create sa <name>` → `kubectl create rolebinding <name> --role=<role> --serviceaccount=<ns>:<sa>`.
- CSR approval flow: `kubectl certificate approve <csr-name>`. Know how to generate a CSR, submit it, approve it, and extract the certificate.
- Candidates report RBAC questions in almost every exam sitting.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Create ServiceAccount ci-runner in ns dev, create Role pod-reader allowing get/list/watch on pods, bind via RoleBinding."** (~6% weight per ExamCert. Multiple candidates)
- **"Create ClusterRole and ClusterRoleBinding for cross-namespace access."** Verify with `kubectl auth can-i`. (Multiple reports)
- **Gotcha: ClusterRole + RoleBinding = namespace-scoped grant** (not cluster-wide). Candidates report getting caught by this.

### Readiness Gate

You are ready to move on when you can:
- [ ] Create Role + RoleBinding + ServiceAccount imperatively in under 3 minutes from memory
- [ ] Verify with `kubectl auth can-i --as=system:serviceaccount:ns:sa` without docs
- [ ] Explain the difference between ClusterRole+ClusterRoleBinding vs ClusterRole+RoleBinding

## Prepare underlying infrastructure for installing a Kubernetes cluster

### Exam-Allowed Docs

- [Production Environment Overview](https://kubernetes.io/docs/setup/production-environment/)
- [Container Runtimes](https://kubernetes.io/docs/setup/production-environment/container-runtimes/)
- [Installing kubeadm](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/install-kubeadm/)

### Learning Resources

- [Kubernetes the Hard Way — Kelsey Hightower](https://github.com/kelseyhightower/kubernetes-the-hard-way)

### Exam Tips

- Understand the prerequisites: swap disabled, correct ports open, container runtime (containerd) installed.
- Know the `kubeadm init` prerequisites: `br_netfilter` module loaded, `net.bridge.bridge-nf-call-iptables = 1`.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- Not a standalone question — embedded in kubeadm init tasks as pre-steps. Candidates report needing to disable swap, load kernel modules (`br_netfilter`, `overlay`), set sysctl params before `kubeadm init`.

### Readiness Gate

You are ready to move on when you can:
- [ ] List the 4 prerequisite steps (swap off, kernel modules, sysctl, container runtime) without docs
- [ ] Run `swapoff -a`, `modprobe br_netfilter`, and sysctl commands from memory

## Create and manage Kubernetes clusters using kubeadm

### Exam-Allowed Docs

- [Creating a cluster with kubeadm](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/)
- [kubeadm init](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-init/)
- [kubeadm join](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-join/)
- [kubeadm token](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-token/)

### Learning Resources

- [Killercoda — Free CKA Scenarios](https://killercoda.com/)

### Exam Tips

- Memorize the flow: `kubeadm init --pod-network-cidr=...` → copy kubeconfig → install CNI → `kubeadm token create --print-join-command` → join worker nodes.
- Bookmark the `kubeadm init` reference page — it has the exact flags you'll need.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Bootstrap a cluster using kubeadm init with config file."** (Multiple candidates)
- **"Join a worker node using kubeadm join with token."** (Multiple reports)
- **"Inspect certificate expiry using openssl x509."** (Reported by @dilancs)
- One candidate: "I must have installed kubeadm clusters a hundred times."
- **etcd backup/restore** (~8% of exam): "Take snapshot using `etcdctl snapshot save` with TLS flags (`--cacert --cert --key`), restore to `/var/lib/etcd-restore`." Multiple candidates call this the single most important task to memorize.

### Readiness Gate

You are ready to move on when you can:
- [ ] Complete `kubeadm init` + join a worker in under 10 minutes on a fresh VM
- [ ] Run `etcdctl snapshot save` and `etcdctl snapshot restore` with all 3 TLS flags from memory
- [ ] One candidate: "Practice etcd backup/restore until you can do it in your sleep" 

## Manage the lifecycle of Kubernetes clusters

### Exam-Allowed Docs

- [Upgrading kubeadm clusters](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/)
- [Operating etcd clusters for Kubernetes](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [Safely Drain a Node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/)

### Learning Resources

- [CKA Exercises — GitHub](https://github.com/chadmcrowell/CKA-Exercises)
- [My CKA Exam-Day Experience — DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)

### Exam Tips

- **kubeadm upgrade workflow** (heavily tested): `kubectl drain <node> --ignore-daemonsets` → upgrade kubeadm package → `kubeadm upgrade plan` → `kubeadm upgrade apply v1.x.y` → upgrade kubelet/kubectl packages → `systemctl daemon-reload && systemctl restart kubelet` → `kubectl uncordon <node>`.
- **etcd backup** (appears in most exams):
  ```bash
  ETCDCTL_API=3 etcdctl snapshot save /opt/etcd-backup.db \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt \
    --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key
  ```
- **etcd restore**:
  ```bash
  ETCDCTL_API=3 etcdctl snapshot restore /opt/etcd-backup.db \
    --data-dir=/var/lib/etcd-backup
  ```
  Then update `/etc/kubernetes/manifests/etcd.yaml` to point `--data-dir` to `/var/lib/etcd-backup`.
- **Note:** In etcd 3.6+, `etcdctl snapshot restore` has been removed. Use `etcdutl snapshot restore` instead (works offline, no certs needed).
- Certificate paths are always `/etc/kubernetes/pki/etcd/` on kubeadm clusters. Memorize this.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Upgrade control-plane from v1.29 to v1.30 using kubeadm."** (~6% weight) Full sequence: drain → `kubeadm upgrade plan` → `kubeadm upgrade apply` → upgrade kubelet/kubectl → uncordon. (ExamCert, CertLabs, techiescamp)
- Must include `apt-mark unhold/hold` for kubelet and kubectl packages.

### Readiness Gate

You are ready to move on when you can:
- [ ] Complete the full control-plane upgrade sequence from memory including apt commands
- [ ] Know the correct drain flags: `--ignore-daemonsets --delete-emptydir-data`
- [ ] Upgrade kubelet on a worker node (drain → apt upgrade → restart kubelet → uncordon)

## Implement and configure a highly-available control plane

### Exam-Allowed Docs

- [Creating Highly Available Clusters with kubeadm](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/high-availability/)
- [Control Plane-Node Communication](https://kubernetes.io/docs/concepts/architecture/control-plane-node-communication/)
- [Options for HA Topology](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/ha-topology/)

### Learning Resources

- [Kubernetes HA Architecture — CNCF Blog](https://www.cncf.io/blog/)

### Exam Tips

- Understand the two HA topologies: stacked etcd (etcd on control plane nodes) vs. external etcd.
- Know how to join additional control plane nodes: `kubeadm join ... --control-plane --certificate-key <key>`.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- No standalone task reported. Appears as troubleshooting context — broken kube-apiserver/scheduler static pods with hostPath mismatches.
- **etcd restore with changed data-dir** requires updating the static pod manifest's `hostPath.path` to match.

### Readiness Gate

You are ready to move on when you can:
- [ ] Explain stacked vs external etcd topology
- [ ] List all files in `/etc/kubernetes/manifests/` and what each controls
- [ ] After etcd restore with new data-dir, update the etcd static pod manifest to point to the new path

## Use Helm and Kustomize to install cluster components

### Exam-Allowed Docs

- [Managing Kubernetes Objects Using Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [kubectl apply Reference](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/)

> **Important:** The CKA exam also allows access to [Helm Documentation (helm.sh/docs)](https://helm.sh/docs/). kubernetes.io has limited Helm coverage. Bookmark the Helm docs separately.

### Learning Resources

- [Helm Quickstart Guide](https://helm.sh/docs/intro/quickstart/)
- [Kustomize — kubernetes-sigs](https://kustomize.io/)

### Exam Tips

- Helm and Kustomize were added to the CKA curriculum in February 2025 and caught many candidates off guard (2025 curriculum update).
- **Helm commands to know cold:** `helm repo add`, `helm repo update`, `helm install`, `helm upgrade`, `helm list`, `helm uninstall`, `helm search repo`.
- **Kustomize commands:** `kubectl apply -k <dir>`, `kubectl kustomize <dir>`.
- Know how to create a basic `kustomization.yaml` with `resources:` and `patchesStrategicMerge:`.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Apply Kustomize overlay using `kubectl apply -k ./overlays/dev`."** (CertLabs, 1 task reported)
- **Helm: install a chart, upgrade a release, rollback.** Candidates note Helm/Kustomize is new post-Feb 2025 curriculum.
- **Gotcha:** `kubectl apply -k <dir>` takes a directory, not a file. `kustomize.io` docs are NOT exam-allowed — only the kubernetes.io Kustomize page.

### Readiness Gate

You are ready to move on when you can:
- [ ] Run `helm install myrelease bitnami/nginx`, `helm upgrade`, `helm rollback` from memory
- [ ] Run `kubectl apply -k .` and know it takes a directory
- [ ] Know which docs are exam-allowed (kubernetes.io Kustomize page, NOT kustomize.io)

## Understand extension interfaces (CNI, CSI, CRI, etc.)

### Exam-Allowed Docs

- [Cluster Networking](https://kubernetes.io/docs/concepts/cluster-administration/networking/)
- [Network Plugins](https://kubernetes.io/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/)
- [Container Runtime Interface (CRI)](https://kubernetes.io/docs/concepts/architecture/cri/)
- [Container Storage Interface (CSI)](https://kubernetes.io/docs/concepts/storage/volumes/#csi)

### Learning Resources

- [CNI Specification — containernetworking/cni](https://github.com/containernetworking/cni)

### Exam Tips

- You likely won't be asked to implement a CNI plugin from scratch, but you should understand what CNI, CSI, and CRI are and how they plug into Kubernetes.
- Know how to install a CNI plugin (e.g., Calico, Flannel) after `kubeadm init` — this is part of the cluster bootstrap workflow.
- CNI config lives in `/etc/cni/net.d/` and binaries in `/opt/cni/bin/`.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Install CNI plugin (Calico via Tigera Operator) on a fresh cluster."** (Multiple reports)
- **`ls /etc/cni/net.d/` to identify installed CNI plugin.** (Reported task)
- **Gotcha: Flannel does NOT support NetworkPolicy.** If your cluster uses Flannel, NetworkPolicy questions are unanswerable.

### Readiness Gate

You are ready to move on when you can:
- [ ] Install Calico CNI on a fresh cluster from a URL
- [ ] Verify CNI is working: `kubectl get nodes` shows Ready + pods in `kube-system` running
- [ ] Know CNI config directory: `/etc/cni/net.d/`

## Understand CRDs, install and configure operators

### Exam-Allowed Docs

- [Custom Resources](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/)
- [Extend the Kubernetes API with CustomResourceDefinitions](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/)
- [Operator Pattern](https://kubernetes.io/docs/concepts/extend-kubernetes/operator/)

### Learning Resources

- [OperatorHub.io](https://operatorhub.io/)

### Exam Tips

- CRDs were added to the CKA in the February 2025 curriculum update (2025 curriculum update).
- Know how to create a CRD YAML and apply it, then create a custom resource instance.
- Understand that an Operator = CRD + custom controller.
- Practice: `kubectl get crd`, `kubectl describe crd <name>`, `kubectl get <custom-resource>`.


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **`kubectl get crd`, `kubectl describe crd <name>`, create/delete a CRD instance.** Post-Nov 2024 curriculum addition — fewer candidate reports available.
- **Remove annotations from a CRD resource.** (Reported task)
- Understand operator pattern: CRD + controller working together.

### Readiness Gate

You are ready to move on when you can:
- [ ] `kubectl get crd` → find a CRD → create/delete an instance of it
- [ ] Use `kubectl explain <custom-resource>` to discover a CRD's fields
- [ ] Know what an operator is: CRD (the "what") + controller (the "how")
