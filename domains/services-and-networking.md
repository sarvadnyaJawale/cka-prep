# Services & Networking (20%)

## Understand connectivity between Pods

### Exam-Allowed Docs

- [Cluster Networking](https://kubernetes.io/docs/concepts/cluster-administration/networking/)
- [Connecting Applications with Services](https://kubernetes.io/docs/concepts/services-networking/connect-applications-service/)
- [DNS for Services and Pods](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)

### Learning Resources

- [Killercoda — CKA Scenarios](https://killercoda.com/killer-shell-cka)
- [CKA Exam Guide — k8s.guide](https://www.k8s.guide/certifications/cka/)

### Exam Tips

- Understand the flat Pod network model: every Pod gets its own IP, every Pod can reach every other Pod without NAT.
- Know the difference between Service CIDR and Pod CIDR — `kubectl cluster-info dump | grep -i cidr` helps during the exam.
- Practice `kubectl run` to create test pods and `kubectl exec` to verify connectivity between them.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- Typically tested implicitly through Service and NetworkPolicy tasks rather than standalone.
- Understand: every Pod gets a unique IP, Pods can reach each other directly (flat network, no NAT).

### Readiness Gate

You are ready to move on when you can:
- [ ] Explain Pod-to-Pod communication without NAT in one sentence
- [ ] Know that CNI plugin implements the flat network — without it, nodes stay NotReady

## Define and enforce Network Policies

### Exam-Allowed Docs

- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Declare Network Policy](https://kubernetes.io/docs/tasks/administer-cluster/declare-network-policy/)

### Learning Resources

- [Killercoda — CKA Scenarios](https://killercoda.com/killer-shell-cka)
- [My CKA Exam-Day Experience — DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)
- [CKA Certified Kubernetes Administrator Guide — GitHub](https://github.com/theplatformlab/CKA-Certified-Kubernetes-Administrator)

### Exam Tips

- Candidates report NetworkPolicy tasks with both ingress and egress rules using `podSelector` and `namespaceSelector` together.
- Default deny policies are common: an empty `podSelector: {}` with no ingress rules blocks all inbound traffic to a namespace.
- Remember: NetworkPolicy requires a CNI plugin that supports it (Calico, Cilium). The exam environment has one pre-installed.
- Practice writing policies from scratch — don't rely on copying from docs during the exam; the YAML structure for `ingress.from` and `egress.to` with mixed selectors is easy to get wrong under time pressure.
- **DNS egress gotcha:** when writing egress rules, always allow DNS (UDP port 53) or all name resolution breaks. Candidates report losing points by forgetting this.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Create NetworkPolicy backend-allow-frontend: allow ingress only from pods labeled role=frontend in namespace webapp to pods labeled role=backend."** (Shoeb, 2026 — Medium)
- **"Create default-deny NetworkPolicy in namespace secure."** (techiescamp Q19)
- **DNS egress gotcha: egress policy MUST allow UDP port 53 or DNS resolution breaks.** (techwithmohamed, multiple reports)
- One candidate: "wasted 20 minutes on NetworkPolicy syntax and missed pass mark by 4%." 

### Readiness Gate

You are ready to move on when you can:
- [ ] Write a NetworkPolicy with `namespaceSelector` + `podSelector` ingress rule from memory
- [ ] Write a default-deny ingress policy from memory
- [ ] Know to allow DNS (UDP 53) on egress policies — forgetting this breaks all name resolution

## Use ClusterIP, NodePort, LoadBalancer service types and endpoints

### Exam-Allowed Docs

- [Service](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Connecting Applications with Services](https://kubernetes.io/docs/concepts/services-networking/connect-applications-service/)
- [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)

### Learning Resources

- [CKA Exercises — GitHub](https://github.com/chadmcrowell/CKA-Exercises)
- [Kubernetes Operations Runbook — GitHub](https://github.com/sv222/k8s-operations-runbook)

### Exam Tips

- `kubectl expose` is the fastest way to create a Service during the exam: `kubectl expose deployment nginx --port=80 --target-port=80 --type=NodePort`.
- Know the port fields: `port` (Service port), `targetPort` (container port), `nodePort` (host port for NodePort type, 30000-32767 range).
- Candidates report being asked to create Services and then verify they work with `curl` or `wget` from within the cluster.
- ClusterIP is the default type — if you omit `--type`, you get ClusterIP.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Expose Deployment frontend as ClusterIP on port 80, targetPort 8080."** `kubectl expose deployment frontend --port=80 --target-port=8080 --type=ClusterIP`. (Ahmed Zidan)
- **"Create NodePort service api-nodeport on port 8080, nodePort 30080."** (techiescamp Q18)

### Readiness Gate

You are ready to move on when you can:
- [ ] `kubectl expose` with all three service types from memory
- [ ] Know the port trinity: `port` (Service), `targetPort` (container), `nodePort` (node)
- [ ] Debug a Service with no endpoints: check `kubectl get endpoints` → compare selectors to pod labels

## Use the Gateway API to manage Ingress traffic

### Exam-Allowed Docs

- [Gateway API](https://kubernetes.io/docs/concepts/services-networking/gateway/)
- [Gateway API Documentation (gateway-api.sigs.k8s.io)](https://gateway-api.sigs.k8s.io/)

### Learning Resources

- [CKA Certified Kubernetes Administrator Guide — GitHub](https://github.com/theplatformlab/CKA-Certified-Kubernetes-Administrator) — covers Gateway API additions from the Feb 2025 curriculum update

### Exam Tips

- Gateway API was added to the CKA curriculum in February 2025 and caught many candidates off guard.
- Key resources to understand: `GatewayClass`, `Gateway`, and `HTTPRoute`.
- Gateway API is the successor to Ingress — it separates infrastructure concerns (GatewayClass/Gateway managed by cluster operators) from routing concerns (HTTPRoute managed by application developers).
- During the exam, both the kubernetes.io Gateway API page AND `gateway-api.sigs.k8s.io` are allowed. Bookmark both.
- Candidates report 3-5 Gateway API questions. Common task: "Transition a web service from Ingress to Gateway API" using GatewayClass → Gateway → HTTPRoute.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Route traffic for two URL paths to two different backend services using HTTPRoute."** (Sailor.sh: "expect 3-5 Gateway API questions")
- **"Create GatewayClass and Gateway resources."** (2025 curriculum addition)
- Candidates report being underprepared for Gateway API — it's new and unfamiliar.

### Readiness Gate

You are ready to move on when you can:
- [ ] Write an HTTPRoute with path-based routing from memory
- [ ] Know the resource chain: GatewayClass → Gateway → HTTPRoute
- [ ] Reference `gateway-api.sigs.k8s.io` docs — these are exam-allowed. Bookmark them.

## Know how to use Ingress controllers and Ingress resources

### Exam-Allowed Docs

- [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [Ingress Controllers](https://kubernetes.io/docs/concepts/services-networking/ingress-controllers/)

### Learning Resources

- [CKA Exercises — GitHub](https://github.com/chadmcrowell/CKA-Exercises)

### Exam Tips

- Candidates report creating Ingress resources with TLS termination and path-based routing.
- Know the annotation for the Ingress class: `ingressClassName` field (not the deprecated `kubernetes.io/ingress.class` annotation).
- Practice writing an Ingress with multiple paths routing to different backend Services.
- The Ingress controller is pre-installed in the exam — you create the Ingress resource, not the controller.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Create Ingress app-ingress routing to api-svc:80."** (techiescamp Q21)
- **Path-based and host-based Ingress routing.** (Multiple sources)
- Ingress remains on the exam alongside Gateway API. Both may appear.

### Readiness Gate

You are ready to move on when you can:
- [ ] Write an Ingress with two path rules without docs
- [ ] Know `ingressClassName` replaces the deprecated annotation
- [ ] Know the difference: Ingress (L7, host/path routing) vs Gateway API (more flexible, role separation)

## Understand and use CoreDNS

### Exam-Allowed Docs

- [DNS for Services and Pods](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Debugging DNS Resolution](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/)
- [Using CoreDNS for Service Discovery](https://kubernetes.io/docs/tasks/administer-cluster/coredns/)

### Learning Resources

- [My CKA Exam-Day Experience — DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)
- [CKA Exam Guide — kubectl commands you must know cold](https://certojob.com/certifications/devops-kubernetes/cka-exam-guide-the-kubectl-commands-you-must-know-cold)

### Exam Tips

- DNS troubleshooting is a common exam task: spin up a debug pod (`kubectl run tmp --image=busybox:1.28 --rm -it -- nslookup <service-name>`) to test resolution.
- Know the DNS record format: `<service>.<namespace>.svc.cluster.local`.
- CoreDNS runs as a Deployment in `kube-system` — check its ConfigMap (`kubectl -n kube-system get cm coredns -o yaml`) for Corefile configuration.
- Candidates report tasks involving custom DNS entries and verifying service discovery across namespaces.


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Diagnose why a pod cannot resolve a service name."** Check CoreDNS pods → pod's `/etc/resolv.conf` → NetworkPolicies blocking port 53. (ExamCert, Sailor.sh)
- **"Verify DNS using nslookup from a dnsutils pod."** `kubectl run dnsutils --image=registry.k8s.io/e2e-test-images/agnhost:2.39 -- nslookup kubernetes.default`. (Multiple sources)

### Readiness Gate

You are ready to move on when you can:
- [ ] Run the dnsutils nslookup command from memory
- [ ] Know CoreDNS runs as Deployment in `kube-system`, config in ConfigMap `coredns`
- [ ] Debug DNS: check CoreDNS pods running → check `/etc/resolv.conf` → check NetworkPolicies
