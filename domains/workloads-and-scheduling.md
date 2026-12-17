# Workloads & Scheduling (15%)

## Understand application deployments and how to perform rolling update and rollbacks

### Exam-Allowed Docs

- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [ReplicaSets](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/)
- [Performing a Rolling Update](https://kubernetes.io/docs/tutorials/kubernetes-basics/update/update-intro/)

### Learning Resources

- [Killercoda — Free CKA Scenarios](https://killercoda.com/)

### Exam Tips

- Know `kubectl rollout status`, `kubectl rollout history`, and `kubectl rollout undo deployment/<name> --to-revision=<n>`.
- Understand `.spec.strategy.rollingUpdate.maxSurge` and `maxUnavailable` — candidates report being asked to modify these values.
- Practice creating deployments imperatively: `kubectl create deployment nginx --image=nginx --replicas=3`.
- Rolling updates happen automatically when you update `.spec.template`. A change to labels or replicas alone does not trigger a rollout.

### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Create Deployment myapp with 3 replicas, nginx image. Scale to 5."** (Ahmed Zidan)
- **"Update a Deployment's image, verify rollout status, then rollback to previous revision."** (techiescamp Q6/Q7)
- **"Fix a broken Deployment broken-app in namespace production."** (techiescamp Q33)

### Readiness Gate

You are ready to move on when you can:
- [ ] `kubectl create deployment`, `kubectl set image`, `kubectl rollout undo` — all from memory
- [ ] `kubectl rollout status` and `kubectl rollout history` without looking at docs
- [ ] Debug a Deployment stuck at 0 available replicas (check events, pod status, image name)

---

## Use ConfigMaps and Secrets to configure applications

### Exam-Allowed Docs

- [ConfigMaps](https://kubernetes.io/docs/concepts/configuration/configmap/)
- [Secrets](https://kubernetes.io/docs/concepts/configuration/secret/)
- [Configure a Pod to Use a ConfigMap](https://kubernetes.io/docs/tasks/configure-pod-container/configure-pod-configmap/)
- [Distribute Credentials Securely Using Secrets](https://kubernetes.io/docs/tasks/inject-data-application/distribute-credentials-secure/)

### Learning Resources

- [Killercoda — Free CKA Scenarios](https://killercoda.com/)

### Exam Tips

- Know both ways to consume ConfigMaps/Secrets: as environment variables (`envFrom`, `env[].valueFrom`) and as mounted volumes.
- Create them imperatively: `kubectl create configmap app-config --from-literal=key=value` and `kubectl create secret generic db-creds --from-literal=password=pass123`.
- Secrets are base64 encoded, not encrypted. When creating from a YAML manifest, values must be base64 encoded; `--from-literal` handles encoding for you.
- Candidates report tasks asking to mount a specific key from a ConfigMap as a file at a given path inside a container.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Create a ConfigMap from literal values, mount as env vars in a Pod."** (techiescamp Q8/Q9)
- **"Create a Secret, reference it as environment variables."** (Multiple sources)
- Both `envFrom` (whole ConfigMap) and `env.valueFrom.configMapKeyRef` (single key) tested.

### Readiness Gate

You are ready to move on when you can:
- [ ] Create ConfigMap + Secret and inject into a Pod both ways (env vars + volume mount) without docs
- [ ] Know the difference: `envFrom` (all keys) vs `env.valueFrom.configMapKeyRef` (single key)
- [ ] Know Secrets are base64-encoded, not encrypted — `echo -n 'value' | base64`

## Configure workload autoscaling

### Exam-Allowed Docs

- [Horizontal Pod Autoscaler](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/)
- [HPA Walkthrough](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/)

### Learning Resources

- [Killercoda — Free CKA Scenarios](https://killercoda.com/)

### Exam Tips

- Create HPA imperatively: `kubectl autoscale deployment nginx --cpu-percent=50 --min=1 --max=10`.
- HPA requires the Metrics Server to be running in the cluster. If `kubectl top pods` returns an error, metrics-server may not be deployed.
- Know how to check HPA status: `kubectl get hpa` shows current/target CPU and replica counts.
- Understand that HPA works with Deployments, ReplicaSets, and StatefulSets — but exam tasks typically use Deployments.

---


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Create HPA that scales Deployment between 2-10 replicas at 70% CPU."** `kubectl autoscale deployment myapp --min=2 --max=10 --cpu-percent=70`. (CKA Revision Guide 2026, Hackers Vanguard)
- **"Troubleshoot HPA showing unknown target."** Two causes: no CPU requests on pods, or metrics-server not installed.

### Readiness Gate

You are ready to move on when you can:
- [ ] Create an HPA imperatively with `kubectl autoscale` from memory
- [ ] Know the two causes of `<unknown>` targets: missing CPU requests on pods, or metrics-server not running
- [ ] Set CPU resource requests on a Deployment (required for HPA to work)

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

- [Killercoda — Free CKA Scenarios](https://killercoda.com/)
- [My CKA Exam-Day Experience — DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)

### Exam Tips

- Know when to use each primitive: Deployment for stateless apps, StatefulSet for stateful (stable network identity, ordered deploy), DaemonSet for per-node agents (logging, monitoring), Job for batch, CronJob for scheduled tasks.
- Candidates report tasks like: "create a CronJob that runs every 5 minutes" — know the cron schedule syntax (`*/5 * * * *`).
- DaemonSet questions often involve running a logging or monitoring agent on every node. Know that DaemonSets bypass the scheduler by default.
- Self-healing: if a Pod managed by a ReplicaSet/Deployment is deleted, the controller recreates it. Standalone Pods do not self-heal.
- **Init Containers** are frequently tested. Common task: "Add an init container that creates a file before the main container starts." Pattern: `initContainers:` with busybox running `until nc -z mydb 3306; do sleep 2; done` to wait for a dependency.
- **Sidecar Containers** (GA in Kubernetes 1.29): log collection sidecars sharing volumes with the main container. Know the `restartPolicy: Always` field on an init container that makes it a native sidecar.

### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Create a CronJob that runs every 5 minutes."** Schedule: `*/5 * * * *`. (Multiple candidate reports)
- **"Create a Pod with an init container that completes before main container starts."** (2025 curriculum addition, Sailor.sh)
- **"Sidecar container pattern."** New in Feb 2025 update — `restartPolicy: Always` on the sidecar container.

### Readiness Gate

You are ready to move on when you can:
- [ ] Write a CronJob spec with schedule `*/5 * * * *` from memory
- [ ] Write a Pod with `initContainers` from memory
- [ ] Know sidecar containers use `restartPolicy: Always` on the container (not the Pod)
- [ ] Know when to use each: DaemonSet (every node), StatefulSet (stable identity), Job (run-to-completion)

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

- [Killercoda — Free CKA Scenarios](https://killercoda.com/)
- [CKA Exercises — GitHub](https://github.com/chadmcrowell/CKA-Exercises)

### Exam Tips

- `nodeSelector` is the simplest way to constrain a Pod to specific nodes: add a label to the node (`kubectl label node worker-1 disktype=ssd`) then set `nodeSelector` in the Pod spec.
- `nodeAffinity` is more expressive: `requiredDuringSchedulingIgnoredDuringExecution` (hard) vs `preferredDuringSchedulingIgnoredDuringExecution` (soft).
- Taints go on nodes (`kubectl taint nodes node1 key=value:NoSchedule`), tolerations go on Pods. Know the three effects: `NoSchedule`, `PreferNoSchedule`, `NoExecute`.
- Resource requests vs limits: requests = what the scheduler uses to place the Pod; limits = max the container can use. Know the QoS classes: Guaranteed (requests == limits), Burstable (requests < limits), BestEffort (no requests/limits).
- LimitRange sets default/min/max resource constraints per container in a namespace. ResourceQuota sets aggregate limits per namespace.
- Candidates report being asked to schedule a Pod on a specific node using nodeAffinity, and to taint a node and add tolerations to a Pod.


### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Schedule a pod on a node with label env=prod using nodeSelector."** (Ahmed Zidan)
- **"Taint a node and add tolerations to a Pod."** (techiescamp Q10, multiple sources)
- **"Node affinity: schedule pod only on nodes matching specific labels."** (Sailor.sh: "pod topology" focus)

### Readiness Gate

You are ready to move on when you can:
- [ ] Apply a taint, write a matching toleration, and use nodeSelector — all without docs
- [ ] Set CPU/memory requests and limits from memory
- [ ] Know the difference: nodeSelector (simple match) vs nodeAffinity (complex rules with operators)
