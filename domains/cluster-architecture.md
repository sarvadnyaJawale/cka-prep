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

- [KodeKloud — RBAC Lab](https://kodekloud.com/courses/certified-kubernetes-administrator-cka/)
- [Killer.sh CKA Simulator — RBAC scenarios](https://killer.sh/)

### Exam Tips

- Practice creating Role, ClusterRole, RoleBinding, and ClusterRoleBinding from scratch with `kubectl create role` and `kubectl create clusterrole`.
- Know how to create a ServiceAccount with specific permissions: `kubectl create sa <name>` → `kubectl create rolebinding <name> --role=<role> --serviceaccount=<ns>:<sa>`.
- CSR approval flow: `kubectl certificate approve <csr-name>`. Know how to generate a CSR, submit it, approve it, and extract the certificate.
- Candidates report RBAC questions in almost every exam sitting.

---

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

## Create and manage Kubernetes clusters using kubeadm

### Exam-Allowed Docs

- [Creating a cluster with kubeadm](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/)
- [kubeadm init](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-init/)
- [kubeadm join](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-join/)
- [kubeadm token](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-token/)

### Learning Resources

- [KodeKloud — Cluster Installation Lab](https://kodekloud.com/courses/certified-kubernetes-administrator-cka/)

### Exam Tips

- Memorize the flow: `kubeadm init --pod-network-cidr=...` → copy kubeconfig → install CNI → `kubeadm token create --print-join-command` → join worker nodes.
- Bookmark the `kubeadm init` reference page — it has the exact flags you'll need.

---

## Manage the lifecycle of Kubernetes clusters

### Exam-Allowed Docs

- [Upgrading kubeadm clusters](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/)
- [Operating etcd clusters for Kubernetes](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [Safely Drain a Node](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/)

### Learning Resources

- [CKA 2025 Isn't Harder — 3-Attempt Story](https://aws.plainenglish.io/cka-2025-isnt-harder-here-s-my-3-attempt-story-to-prove-it-44a0a04757b3)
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

## Use Helm and Kustomize to install cluster components

### Exam-Allowed Docs

- [Managing Kubernetes Objects Using Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [Declarative Management with Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)

> **Important:** The CKA exam also allows access to [Helm Documentation (helm.sh/docs)](https://helm.sh/docs/). kubernetes.io has limited Helm coverage. Bookmark the Helm docs separately.

### Learning Resources

- [Helm Quickstart Guide](https://helm.sh/docs/intro/quickstart/)
- [Kustomize — kubernetes-sigs](https://kustomize.io/)

### Exam Tips

- Helm and Kustomize were added to the CKA curriculum in February 2025 and caught many candidates off guard ([CKA Exam Difficulty 2026](https://passitexams.com/articles/cka-exam-difficulty/)).
- **Helm commands to know cold:** `helm repo add`, `helm repo update`, `helm install`, `helm upgrade`, `helm list`, `helm uninstall`, `helm search repo`.
- **Kustomize commands:** `kubectl apply -k <dir>`, `kubectl kustomize <dir>`.
- Know how to create a basic `kustomization.yaml` with `resources:` and `patchesStrategicMerge:`.

---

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

## Understand CRDs, install and configure operators

### Exam-Allowed Docs

- [Custom Resources](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/)
- [Extend the Kubernetes API with CustomResourceDefinitions](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/)
- [Operator Pattern](https://kubernetes.io/docs/concepts/extend-kubernetes/operator/)

### Learning Resources

- [OperatorHub.io](https://operatorhub.io/)

### Exam Tips

- CRDs were added to the CKA in the February 2025 curriculum update ([CKA Exam Difficulty 2026](https://passitexams.com/articles/cka-exam-difficulty/)).
- Know how to create a CRD YAML and apply it, then create a custom resource instance.
- Understand that an Operator = CRD + custom controller.
- Practice: `kubectl get crd`, `kubectl describe crd <name>`, `kubectl get <custom-resource>`.
