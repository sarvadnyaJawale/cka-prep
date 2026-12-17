# Storage (10%)

## Implement storage classes and dynamic volume provisioning

> **Exam Tips:** Candidates frequently report tasks like creating a StorageClass with a specific provisioner, setting it as default, and creating a PVC that uses dynamic provisioning. Know `kubectl get sc` and how to annotate a StorageClass as default.

### Exam-Allowed Docs

- [Storage Classes](https://kubernetes.io/docs/concepts/storage/storage-classes/)
- [Dynamic Volume Provisioning](https://kubernetes.io/docs/concepts/storage/dynamic-provisioning/)
- [Change the Default StorageClass](https://kubernetes.io/docs/tasks/administer-cluster/change-default-storage-class/)

### Learning Resources

- [Killercoda — Free CKA Scenarios](https://killercoda.com/)
- [CKA Certified Kubernetes Administrator Guide — GitHub](https://github.com/theplatformlab/CKA-Certified-Kubernetes-Administrator)

### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Create a PV with 500Mi capacity, hostPath, accessMode ReadWriteOnce, reclaimPolicy Retain, storageClassName manual."** (techiescamp, ValidExamDumps, multiple candidates)
- **"Identify the default StorageClass, create a PVC that provisions storage dynamically."** (Sailor.sh, candidate blogs)
- **"Create a custom StorageClass with specific parameters."** (Sailor.sh: "enhanced focus area")

### Readiness Gate

You are ready to move on when you can:
- [ ] Create a PV + PVC + Pod from scratch in under 4 minutes without docs
- [ ] Know `storageClassName: ""` (empty string) binds only to PVs with no StorageClass
- [ ] Set the default StorageClass using the `storageclass.kubernetes.io/is-default-class` annotation

---

## Configure volume types, access modes and reclaim policies

> **Exam Tips:** Expect tasks requiring you to create a PV with a specific access mode (ReadWriteOnce, ReadOnlyMany, ReadWriteMany) and reclaim policy (Retain, Recycle, Delete). Candidates report being asked to change a PV's reclaim policy on an existing volume. Know the difference between hostPath, emptyDir, and NFS volume types.

### Exam-Allowed Docs

- [Volumes — Types Overview](https://kubernetes.io/docs/concepts/storage/volumes/)
- [Persistent Volumes — Access Modes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#access-modes)
- [Persistent Volumes — Reclaiming](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#reclaiming)
- [Persistent Volumes — Full Reference](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)

### Learning Resources

- [CKA Practice Exercises — GitHub](https://github.com/alijahnas/CKA-practice-exercises)
- [My CKA Exam-Day Experience — DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)
- [K8s Operations Runbook — GitHub](https://github.com/sv222/k8s-operations-runbook)

### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- Folded into PV creation tasks — candidates report these as properties you must set correctly, not standalone questions.
- Know: `ReadWriteOnce` (single node), `ReadWriteMany` (multiple nodes), `ReadOnlyMany` (read-only multi-node).
- Know: `Retain` (keep data), `Delete` (remove storage), `Recycle` (deprecated).

### Readiness Gate

You are ready to move on when you can:
- [ ] Recite all 3 access modes and 3 reclaim policies from memory
- [ ] Know that `Recycle` is deprecated — never use it on the exam
- [ ] Set volume mode (`Filesystem` vs `Block`) correctly in a PV spec

---

## Manage persistent volumes and persistent volume claims

> **Exam Tips:** PVC creation and troubleshooting pending PVCs are among the most common storage tasks on the exam. Candidates report needing to create a PV with specific capacity and path, bind it to a PVC, and mount it in a Pod. If a PVC is stuck in Pending, check: StorageClass mismatch, access mode mismatch, or insufficient PV capacity.

### Exam-Allowed Docs

- [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Configure a Pod to Use a PersistentVolume for Storage](https://kubernetes.io/docs/tasks/configure-pod-container/configure-persistent-volume-storage/)
- [Storage Classes](https://kubernetes.io/docs/concepts/storage/storage-classes/)

### Learning Resources

- [CKA Exercises — GitHub](https://github.com/chadmcrowell/CKA-Exercises)
- [Certified Kubernetes Administrator Exam Guide — k8s.guide](https://www.k8s.guide/certifications/cka/)

### PYQs (Candidate-Reported)

> Real tasks reported by candidates. Patterns repeat across sittings.

- **"Create PVC named data-pvc requesting 20Gi from StorageClass fast, mount in Pod at /data."** (DEV.to — Ahmed Zidan)
- **"StatefulSet with volumeClaimTemplates for dynamic storage."** (Sailor.sh: "enhanced focus")

### Readiness Gate

You are ready to move on when you can:
- [ ] Write a Pod spec mounting a PVC at a given path without docs
- [ ] Know `volumes.persistentVolumeClaim.claimName` + `volumeMounts.mountPath` syntax cold
- [ ] Write a StatefulSet `volumeClaimTemplates` block from memory
