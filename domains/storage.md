# Storage (10%)

## Implement storage classes and dynamic volume provisioning

> **Exam Tips:** Candidates frequently report tasks like creating a StorageClass with a specific provisioner, setting it as default, and creating a PVC that uses dynamic provisioning. Know `kubectl get sc` and how to annotate a StorageClass as default.

### Exam-Allowed Docs

- [Storage Classes](https://kubernetes.io/docs/concepts/storage/storage-classes/)
- [Dynamic Volume Provisioning](https://kubernetes.io/docs/concepts/storage/dynamic-provisioning/)
- [Change the Default StorageClass](https://kubernetes.io/docs/tasks/administer-cluster/change-default-storage-class/)

### Learning Resources

- [KodeKloud — Storage Classes Lab](https://kodekloud.com/courses/certified-kubernetes-administrator-cka/)
- [CKA Exam Difficulty 2026 — passitexams.com](https://passitexams.com/articles/cka-exam-difficulty/)
- [CKA Certified Kubernetes Administrator Guide — GitHub](https://github.com/theplatformlab/CKA-Certified-Kubernetes-Administrator)

## Configure volume types, access modes and reclaim policies

> **Exam Tips:** Expect tasks requiring you to create a PV with a specific access mode (ReadWriteOnce, ReadOnlyMany, ReadWriteMany) and reclaim policy (Retain, Recycle, Delete). Candidates report being asked to change a PV's reclaim policy on an existing volume. Know the difference between hostPath, emptyDir, and NFS volume types.

### Exam-Allowed Docs

- [Volumes — Types Overview](https://kubernetes.io/docs/concepts/storage/volumes/)
- [Persistent Volumes — Access Modes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#access-modes)
- [Persistent Volumes — Reclaiming](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#reclaiming)
- [Persistent Volumes — Full Reference](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)

### Learning Resources

- [killer.sh CKA Simulator](https://killer.sh/) — Storage scenarios closely mirror real exam tasks
- [My CKA Exam-Day Experience — DEV Community](https://dev.to/shahzadahmad91/my-cka-exam-day-experience-what-went-right-what-went-wrong-and-lessons-learned-5gd3)
- [K8s Operations Runbook — GitHub](https://github.com/sv222/k8s-operations-runbook)

## Manage persistent volumes and persistent volume claims

> **Exam Tips:** PVC creation and troubleshooting pending PVCs are among the most common storage tasks on the exam. Candidates report needing to create a PV with specific capacity and path, bind it to a PVC, and mount it in a Pod. If a PVC is stuck in Pending, check: StorageClass mismatch, access mode mismatch, or insufficient PV capacity.

### Exam-Allowed Docs

- [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Configure a Pod to Use a PersistentVolume for Storage](https://kubernetes.io/docs/tasks/configure-pod-container/configure-persistent-volume-storage/)
- [Storage Classes](https://kubernetes.io/docs/concepts/storage/storage-classes/)

### Learning Resources

- [CKA 2025 Isn't Harder — 3-Attempt Story](https://aws.plainenglish.io/cka-2025-isnt-harder-here-s-my-3-attempt-story-to-prove-it-44a0a04757b3)
- [CKA Practice Test 2026 — ckaexam.com](https://ckaexam.com/)
- [Certified Kubernetes Administrator Exam Guide — k8s.guide](https://www.k8s.guide/certifications/cka/)
