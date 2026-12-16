# Workloads & Scheduling (15%)

## Understand application deployments and how to perform rolling update and rollbacks

### Exam-Allowed Docs

- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [ReplicaSets](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/)
- [Performing a Rolling Update](https://kubernetes.io/docs/tutorials/kubernetes-basics/update/update-intro/)

### Learning Resources

- [KodeKloud — Deployments](https://kodekloud.com/courses/certified-kubernetes-administrator-cka/)
- [CKA Exam Difficulty 2026 — passitexams.com](https://passitexams.com/articles/cka-exam-difficulty/)

### Exam Tips

- Know `kubectl rollout status`, `kubectl rollout history`, and `kubectl rollout undo deployment/<name> --to-revision=<n>`.
- Understand `.spec.strategy.rollingUpdate.maxSurge` and `maxUnavailable` — candidates report being asked to modify these values.
- Practice creating deployments imperatively: `kubectl create deployment nginx --image=nginx --replicas=3`.
- Rolling updates happen automatically when you update `.spec.template`. A change to labels or replicas alone does not trigger a rollout.

---

## Use ConfigMaps and Secrets to configure applications

### Exam-Allowed Docs

- [ConfigMaps](https://kubernetes.io/docs/concepts/configuration/configmap/)
- [Secrets](https://kubernetes.io/docs/concepts/configuration/secret/)
- [Configure a Pod to Use a ConfigMap](https://kubernetes.io/docs/tasks/configure-pod-container/configure-pod-configmap/)
- [Distribute Credentials Securely Using Secrets](https://kubernetes.io/docs/tasks/inject-data-application/distribute-credentials-secure/)

### Learning Resources

- [KodeKloud — ConfigMaps & Secrets Lab](https://kodekloud.com/courses/certified-kubernetes-administrator-cka/)

### Exam Tips

- Know both ways to consume ConfigMaps/Secrets: as environment variables (`envFrom`, `env[].valueFrom`) and as mounted volumes.
- Create them imperatively: `kubectl create configmap app-config --from-literal=key=value` and `kubectl create secret generic db-creds --from-literal=password=pass123`.
- Secrets are base64 encoded, not encrypted. When creating from a YAML manifest, values must be base64 encoded; `--from-literal` handles encoding for you.
- Candidates report tasks asking to mount a specific key from a ConfigMap as a file at a given path inside a container.

---

## Configure workload autoscaling

### Exam-Allowed Docs

- [Horizontal Pod Autoscaler](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)
- [HPA Walkthrough](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/)

### Learning Resources

- [KodeKloud — HPA Lab](https://kodekloud.com/courses/certified-kubernetes-administrator-cka/)

### Exam Tips

- Create HPA imperatively: `kubectl autoscale deployment nginx --cpu-percent=50 --min=1 --max=10`.
- HPA requires the Metrics Server to be running in the cluster. If `kubectl top pods` returns an error, metrics-server may not be deployed.
- Know how to check HPA status: `kubectl get hpa` shows current/target CPU and replica counts.
- Understand that HPA works with Deployments, ReplicaSets, and StatefulSets — but exam tasks typically use Deployments.

---

## Understand the primitives used to create robust, self-healing, application deployments

### Exam-Allowed Docs

- [ReplicaSets](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/)
- [DaemonSets](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/)
- [StatefulSets](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Jobs](https://kubernetes.io/docs/concepts/workloads/controllers/job/)
- [CronJobs](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/)
- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Init Containers](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/)
- [Sidecar Containers](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)

### Learning Resources

- [KodeKloud — Workload Primitives](https://kodekloud.com/courses/certified-kubernetes-administrator-cka/)
- [My CKA Exam-Day Experience — DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)

### Exam Tips

- Know when to use each primitive: Deployment for stateless apps, StatefulSet for stateful (stable network identity, ordered deploy), DaemonSet for per-node agents (logging, monitoring), Job for batch, CronJob for scheduled tasks.
- Candidates report tasks like: "create a CronJob that runs every 5 minutes" — know the cron schedule syntax (`*/5 * * * *`).
- DaemonSet questions often involve running a logging or monitoring agent on every node. Know that DaemonSets bypass the scheduler by default.
- Self-healing: if a Pod managed by a ReplicaSet/Deployment is deleted, the controller recreates it. Standalone Pods do not self-heal.
- **Init Containers** are frequently tested. Common task: "Add an init container that creates a file before the main container starts." Pattern: `initContainers:` with busybox running `until nc -z mydb 3306; do sleep 2; done` to wait for a dependency.
- **Sidecar Containers** (GA in Kubernetes 1.29): log collection sidecars sharing volumes with the main container. Know the `restartPolicy: Always` field on an init container that makes it a native sidecar.

---

## Configure Pod admission and scheduling (limits, node affinity, etc.)

### Exam-Allowed Docs

- [Assigning Pods to Nodes (nodeSelector, Affinity)](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)
- [Taints and Tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)
- [Managing Resources for Containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Configure Quality of Service for Pods](https://kubernetes.io/docs/tasks/configure-pod-container/quality-service-pod/)
- [Limit Ranges](https://kubernetes.io/docs/concepts/policy/limit-range/)
- [Resource Quotas](https://kubernetes.io/docs/concepts/policy/resource-quotas/)
- [Pod Priority and Preemption](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/)

### Learning Resources

- [KodeKloud — Scheduling Lab](https://kodekloud.com/courses/certified-kubernetes-administrator-cka/)
- [CKA 2025 Isn't Harder — 3-Attempt Story](https://aws.plainenglish.io/cka-2025-isnt-harder-here-s-my-3-attempt-story-to-prove-it-44a0a04757b3)

### Exam Tips

- `nodeSelector` is the simplest way to constrain a Pod to specific nodes: add a label to the node (`kubectl label node worker-1 disktype=ssd`) then set `nodeSelector` in the Pod spec.
- `nodeAffinity` is more expressive: `requiredDuringSchedulingIgnoredDuringExecution` (hard) vs `preferredDuringSchedulingIgnoredDuringExecution` (soft).
- Taints go on nodes (`kubectl taint nodes node1 key=value:NoSchedule`), tolerations go on Pods. Know the three effects: `NoSchedule`, `PreferNoSchedule`, `NoExecute`.
- Resource requests vs limits: requests = what the scheduler uses to place the Pod; limits = max the container can use. Know the QoS classes: Guaranteed (requests == limits), Burstable (requests < limits), BestEffort (no requests/limits).
- LimitRange sets default/min/max resource constraints per container in a namespace. ResourceQuota sets aggregate limits per namespace.
- Candidates report being asked to schedule a Pod on a specific node using nodeAffinity, and to taint a node and add tolerations to a Pod.
