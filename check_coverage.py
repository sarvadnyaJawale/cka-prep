import re
from pathlib import Path

CKA_CURRICULUM = {
    "Storage": [
        "Implement storage classes and dynamic volume provisioning",
        "Configure volume types, access modes and reclaim policies",
        "Manage persistent volumes and persistent volume claims",
    ],
    "Troubleshooting": [
        "Troubleshoot clusters and nodes",
        "Troubleshoot cluster components",
        "Monitor cluster and application resource usage",
        "Manage and evaluate container output streams",
        "Troubleshoot services and networking",
    ],
    "Workloads & Scheduling": [
        "Understand application deployments and how to perform rolling update and rollbacks",
        "Use ConfigMaps and Secrets to configure applications",
        "Configure workload autoscaling",
        "Understand the primitives used to create robust, self-healing, application deployments",
        "Configure Pod admission and scheduling (limits, node affinity, etc.)",
    ],
    "Cluster Architecture, Installation & Configuration": [
        "Manage role based access control (RBAC)",
        "Prepare underlying infrastructure for installing a Kubernetes cluster",
        "Create and manage Kubernetes clusters using kubeadm",
        "Manage the lifecycle of Kubernetes clusters",
        "Implement and configure a highly-available control plane",
        "Use Helm and Kustomize to install cluster components",
        "Understand extension interfaces (CNI, CSI, CRI, etc.)",
        "Understand CRDs, install and configure operators",
    ],
    "Services & Networking": [
        "Understand connectivity between Pods",
        "Define and enforce Network Policies",
        "Use ClusterIP, NodePort, LoadBalancer service types and endpoints",
        "Use the Gateway API to manage Ingress traffic",
        "Know how to use Ingress controllers and Ingress resources",
        "Understand and use CoreDNS",
    ],
}

DOMAIN_FILES = {
    "Storage": "storage.md",
    "Troubleshooting": "troubleshooting.md",
    "Workloads & Scheduling": "workloads-and-scheduling.md",
    "Cluster Architecture, Installation & Configuration": "cluster-architecture.md",
    "Services & Networking": "services-and-networking.md",
}

LINK_RE = re.compile(r"\[.*?\]\((https?://[^\s)]+)\)")


def parse_domain_file(path: Path) -> dict:
    text = path.read_text()
    result = {}
    current_competency = None

    for line in text.splitlines():
        if line.startswith("## ") and not line.startswith("### "):
            current_competency = line[3:].strip()
            result[current_competency] = []
        elif current_competency is not None:
            for match in LINK_RE.finditer(line):
                result[current_competency].append(match.group(1))

    return result


def check_full_coverage(domains_dir: Path) -> dict:
    missing_files = []
    gaps = []

    for domain, filename in DOMAIN_FILES.items():
        filepath = domains_dir / filename
        if not filepath.exists():
            missing_files.append(filename)
            for comp in CKA_CURRICULUM[domain]:
                gaps.append({"domain": domain, "competency": comp, "reason": "file missing"})
            continue

        parsed = parse_domain_file(filepath)
        for comp in CKA_CURRICULUM[domain]:
            links = parsed.get(comp, [])
            k8s_links = [l for l in links if "kubernetes.io" in l]
            if not k8s_links:
                gaps.append({"domain": domain, "competency": comp, "reason": "no kubernetes.io link"})

    return {
        "complete": len(gaps) == 0 and len(missing_files) == 0,
        "missing_files": missing_files,
        "gaps": gaps,
    }
