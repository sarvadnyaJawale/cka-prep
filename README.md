# CKA Exam Reference Guide

A verified-complete reference map for the **Certified Kubernetes Administrator (CKA)** exam, organized by official CNCF curriculum domains.

Every competency links to the **exact kubernetes.io documentation** allowed during the exam. If you study only these links, no CKA question should fall outside your preparation.

> **Author:** Sarvadnya Jawle — CNCF KubeAstronaut (CKS, CKA, CKAD, KCSA, KCNA) + AZ-900

## Domains & Weights

| Domain | Weight | File |
|--------|--------|------|
| [Storage](domains/storage.md) | 10% | 3 competencies |
| [Troubleshooting](domains/troubleshooting.md) | 30% | 5 competencies |
| [Workloads & Scheduling](domains/workloads-and-scheduling.md) | 15% | 5 competencies |
| [Cluster Architecture, Installation & Configuration](domains/cluster-architecture.md) | 25% | 8 competencies |
| [Services & Networking](domains/services-and-networking.md) | 20% | 6 competencies |

**Total: 27 competencies, 100% covered**

## How This Repo Works

Each domain file has two sections per competency:

1. **Exam-Allowed Docs** — Only `kubernetes.io` links (the documentation you can reference during the exam)
2. **Learning Resources** — Free community resources (Killercoda, GitHub exercises, blogs) for study (not available during exam)

## Coverage Guarantee

This repo includes a programmatic coverage checker (`check_coverage.py`) that validates:
- All 5 domain files exist
- Every CKA competency has at least one `kubernetes.io` link
- No gaps in the curriculum mapping

Run it yourself:
```bash
python check_coverage.py
```

## Exam Environment

- **Kubernetes version:** Check [CNCF CKA page](https://training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/) for current version
- **Allowed docs during exam:** `kubernetes.io/docs`, `kubernetes.io/blog`, `helm.sh/docs`, `gateway-api.sigs.k8s.io`
- **Exam format:** Performance-based, 2 hours, ~15-20 tasks
- **Pass score:** 66%
- **Retake:** One free retake included

## Exam Tips

- **Troubleshooting is 30%** — master `kubectl describe`, `kubectl logs`, `kubectl get events`, and systemctl for kubelet
- **Know your kubectl shortcuts:** `kubectl run`, `kubectl expose`, `kubectl create` with `--dry-run=client -o yaml`
- **Bookmark key docs pages** in your browser before the exam — you can use bookmarks
- **Practice time management:** ~6 minutes per task average, skip hard ones and return
- **Use the imperative approach** when possible — `kubectl create deployment` is faster than writing YAML
- **etcd backup/restore** appears frequently — practice the exact commands
- **RBAC** is almost guaranteed — know Role, ClusterRole, RoleBinding, ClusterRoleBinding cold
- **kubeadm upgrade** steps: drain → upgrade kubeadm → upgrade apply → upgrade kubelet → uncordon

## Speed Preparation

The CKA is a performance-based exam — knowledge alone doesn't pass it. Time pressure (~6 min/task) is the #1 failure mode reported by candidates.

**Timed practice:**
- Your exam registration includes **2 free killer.sh simulator sessions** (36 hours access each). These are the closest practice to real exam difficulty. Use them in the final week.
- [Killercoda CKA Scenarios](https://killercoda.com/killer-shell-cka) — free interactive labs for building muscle memory before your killer.sh sessions.

**Speed techniques:**
- **Imperative commands over YAML** — `kubectl create deployment nginx --image=nginx --replicas=3` is faster than writing a manifest.
- **`--dry-run=client -o yaml`** — generate YAML templates when you do need manifests: `kubectl run nginx --image=nginx --dry-run=client -o yaml > pod.yaml`.
- **kubectl aliases** — add `alias k=kubectl` and enable bash completion (`source <(kubectl completion bash)`) at the start of the exam.
- **[kubectl Cheat Sheet](https://kubernetes.io/docs/reference/kubectl/cheatsheet/)** — this page is exam-allowed and has every shortcut you need. Bookmark it.
- **Skip-and-return strategy** — if a task takes more than 8 minutes, flag it and move on. Come back after finishing easier tasks.

## Contributing

Found a gap or a broken link? Open an issue or PR. The coverage checker will catch missing competencies automatically.

## License

MIT
