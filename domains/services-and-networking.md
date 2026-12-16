# Services & Networking (20%)

## Understand connectivity between Pods

### Exam-Allowed Docs

- [Cluster Networking](https://kubernetes.io/docs/concepts/cluster-administration/networking/)
- [Connecting Applications with Services](https://kubernetes.io/docs/concepts/services-networking/connect-applications-service/)
- [DNS for Services and Pods](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)

### Learning Resources

- [CKA Exam Difficulty 2026 — passitexams.com](https://passitexams.com/articles/cka-exam-difficulty/) — Services & Networking trips candidates up early; practice Pod-to-Pod and Pod-to-Service flows
- [CKA Exam Guide — k8s.guide](https://www.k8s.guide/certifications/cka/)

### Exam Tips

- Understand the flat Pod network model: every Pod gets its own IP, every Pod can reach every other Pod without NAT.
- Know the difference between Service CIDR and Pod CIDR — `kubectl cluster-info dump | grep -i cidr` helps during the exam.
- Practice `kubectl run` to create test pods and `kubectl exec` to verify connectivity between them.

---

## Define and enforce Network Policies

### Exam-Allowed Docs

- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Declare Network Policy](https://kubernetes.io/docs/tasks/administer-cluster/declare-network-policy/)

### Learning Resources

- [My CKA Exam-Day Experience — DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)
- [CKA Certified Kubernetes Administrator Guide — GitHub](https://github.com/theplatformlab/CKA-Certified-Kubernetes-Administrator)

### Exam Tips

- Candidates report NetworkPolicy tasks with both ingress and egress rules using `podSelector` and `namespaceSelector` together.
- Default deny policies are common: an empty `podSelector: {}` with no ingress rules blocks all inbound traffic to a namespace.
- Remember: NetworkPolicy requires a CNI plugin that supports it (Calico, Cilium). The exam environment has one pre-installed.
- Practice writing policies from scratch — don't rely on copying from docs during the exam; the YAML structure for `ingress.from` and `egress.to` with mixed selectors is easy to get wrong under time pressure.
- **DNS egress gotcha:** when writing egress rules, always allow DNS (UDP port 53) or all name resolution breaks. Candidates report losing points by forgetting this.

---

## Use ClusterIP, NodePort, LoadBalancer service types and endpoints

### Exam-Allowed Docs

- [Service](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Connecting Applications with Services](https://kubernetes.io/docs/concepts/services-networking/connect-applications-service/)
- [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)

### Learning Resources

- [CKA 2025 Isn't Harder — 3-Attempt Story](https://aws.plainenglish.io/cka-2025-isnt-harder-here-s-my-3-attempt-story-to-prove-it-44a0a04757b3)
- [Kubernetes Operations Runbook — GitHub](https://github.com/sv222/k8s-operations-runbook)

### Exam Tips

- `kubectl expose` is the fastest way to create a Service during the exam: `kubectl expose deployment nginx --port=80 --target-port=80 --type=NodePort`.
- Know the port fields: `port` (Service port), `targetPort` (container port), `nodePort` (host port for NodePort type, 30000-32767 range).
- Candidates report being asked to create Services and then verify they work with `curl` or `wget` from within the cluster.
- ClusterIP is the default type — if you omit `--type`, you get ClusterIP.

---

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

## Know how to use Ingress controllers and Ingress resources

### Exam-Allowed Docs

- [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [Ingress Controllers](https://kubernetes.io/docs/concepts/services-networking/ingress-controllers/)

### Learning Resources

- [CKA Exam Difficulty 2026 — passitexams.com](https://passitexams.com/articles/cka-exam-difficulty/)
- [CKA Practice Test 2026 — ckaexam.com](https://ckaexam.com/)

### Exam Tips

- Candidates report creating Ingress resources with TLS termination and path-based routing.
- Know the annotation for the Ingress class: `ingressClassName` field (not the deprecated `kubernetes.io/ingress.class` annotation).
- Practice writing an Ingress with multiple paths routing to different backend Services.
- The Ingress controller is pre-installed in the exam — you create the Ingress resource, not the controller.

---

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
