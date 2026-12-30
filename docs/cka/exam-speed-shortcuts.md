# CKA Exam Speed Shortcuts & Aliases

Collected from passed candidates (89%, 97%, 90%+ scorers). Practice these daily until Jan 2.

---

## First 60 Seconds Setup (Before Question 1)

Run this IMMEDIATELY after the exam terminal loads. Save 20-30 minutes across the exam.

```bash
# Step 1: Aliases & exports (k alias is pre-configured, but verify)
echo 'export do="--dry-run=client -o yaml"' >> ~/.bashrc
echo 'export now="--force --grace-period=0"' >> ~/.bashrc
echo 'alias kn="kubectl config set-context --current --namespace"' >> ~/.bashrc
echo 'alias kaf="kubectl apply -f"' >> ~/.bashrc
source ~/.bashrc

# Step 2: Vim config
cat << 'EOF' >> ~/.vimrc
set nu
set et
set ts=2
set sw=2
set ai
EOF

# Step 3: Helm completion (if helm questions expected)
source <(helm completion bash)

# Step 4: Verify
k version --short
echo $do
```

**Why .bashrc?** Aliases set in one terminal don't carry to new terminals. Putting them in `.bashrc` ensures every new terminal inherits them.

---

## Shell Aliases Quick Reference

| Alias/Export | Expands To | Use Case |
|---|---|---|
| `k` | `kubectl` | Pre-configured in exam |
| `$do` | `--dry-run=client -o yaml` | Generate YAML without applying |
| `$now` | `--force --grace-period=0` | Delete pods instantly (skip 30s wait) |
| `kn <ns>` | `kubectl config set-context --current --namespace <ns>` | Switch namespace fast |
| `kaf <file>` | `kubectl apply -f <file>` | Apply YAML |

### Usage Examples

```bash
# Generate pod YAML
k run nginx --image=nginx $do > pod.yaml

# Generate deployment YAML
k create deploy app --image=nginx $do > deploy.yaml

# Generate service YAML
k expose deploy app --port=80 --target-port=8080 $do > svc.yaml

# Delete pod instantly
k delete pod my-pod $now

# Switch namespace
kn kube-system

# Generate RBAC YAML
k create role viewer --verb=get,list --resource=pods $do > role.yaml
k create rolebinding viewer-rb --role=viewer --user=jane $do > rb.yaml
k create clusterrole cr --verb=get --resource=nodes $do > cr.yaml
k create clusterrolebinding crb --clusterrole=cr --user=jane $do > crb.yaml

# Generate ConfigMap/Secret
k create configmap myconfig --from-literal=key=value $do > cm.yaml
k create secret generic mysecret --from-literal=pass=secret $do > secret.yaml
```

---

## Vim Editor Shortcuts (Essential for YAML Editing)

**INSERT key is DISABLED in the PSI remote desktop.** Use `i` to enter insert mode.

### Navigation

| Key | Action |
|---|---|
| `i` | Enter INSERT mode |
| `Esc` | Return to COMMAND mode |
| `gg` | Go to top of file |
| `G` | Go to bottom of file |
| `50G` | Go to line 50 |
| `0` | Start of line |
| `$` | End of line |
| `w` / `b` | Jump forward / backward by word |
| `Ctrl+d` / `Ctrl+u` | Scroll half-page down / up |

### Editing

| Key | Action |
|---|---|
| `o` | New line BELOW and enter insert |
| `O` | New line ABOVE and enter insert |
| `dd` | Delete current line |
| `5dd` | Delete 5 lines |
| `dG` | Delete from cursor to end of file |
| `yy` | Copy (yank) current line |
| `5yy` | Copy 5 lines |
| `p` | Paste AFTER cursor |
| `P` | Paste BEFORE cursor |
| `u` | Undo |
| `Ctrl+r` | Redo |
| `x` | Delete character under cursor |
| `cw` | Change word (delete word + insert mode) |
| `cc` | Change entire line |
| `A` | Append at end of line (insert mode) |

### Search & Replace

| Key | Action |
|---|---|
| `/pattern` | Search forward for "pattern" |
| `?pattern` | Search backward |
| `n` | Next match |
| `N` | Previous match |
| `:%s/old/new/g` | Replace ALL "old" with "new" in file |
| `:s/old/new/g` | Replace in current line only |

### Multiline Select, Indent & Paste (Critical for YAML)

| Key | Action |
|---|---|
| `Shift+V` | Enter VISUAL LINE mode (select whole lines) |
| `Shift+V` then `j/k` | Select multiple lines up/down |
| `>` (after visual select) | Indent selected block by shiftwidth |
| `<` (after visual select) | Outdent selected block |
| `d` (after visual select) | Delete selected block |
| `y` (after visual select) | Yank (copy) selected block |
| `.` | Repeat last action (indent again) |
| `:set paste` | **MUST USE before pasting multiline YAML** |
| `:set nopaste` | Turn off paste mode after pasting |

### Common YAML Workflow in Vim

```
1. k create deploy app --image=nginx $do > deploy.yaml
2. vim deploy.yaml
3. /containers            (search for containers section)
4. o                      (new line below, insert mode)
5. <paste/type content>
6. Esc
7. Shift+V, select lines, > to fix indent
8. :wq                    (save and quit)
9. kaf deploy.yaml        (apply)
```

### Paste Multiline YAML Safely

```
:set paste     (BEFORE pasting -- prevents auto-indent corruption)
i              (enter insert mode)
Ctrl+Shift+V   (paste from clipboard)
Esc
:set nopaste   (restore normal mode)
```

---

## PSI Remote Desktop Shortcuts

| Action | Shortcut | WARNING |
|---|---|---|
| Copy in terminal | `Ctrl+Shift+C` | |
| Paste in terminal | `Ctrl+Shift+V` | |
| Copy in browser/notepad | `Ctrl+C` | |
| Paste in browser/notepad | `Ctrl+V` | |
| Close browser tab | `Ctrl+Alt+W` | **NEVER use `Ctrl+W` -- kills terminal!** |
| Find in kubernetes.io docs | `Ctrl+F` | |
| Locate cursor | `Ctrl+Alt+K` | |
| Edit command in vim | `Ctrl+x Ctrl+e` | Requires `export EDITOR=vim` |
| Search command history | `Ctrl+R` then type | Fuzzy find previous commands |

---

## kubectl Speed Commands

### Context & Namespace (Do EVERY question)

```bash
# ALWAYS first line of every question
kubectl config use-context <context-name>

# Check current context
kubectl config current-context

# Switch namespace
kn <namespace>

# Verify namespace
k config view --minify | grep namespace
```

### Quick Debugging

```bash
# Pod not starting?
k describe pod <name> -n <ns> | tail -20
k logs <pod> -n <ns>
k logs <pod> -n <ns> --previous    # crashed container logs
k get events --sort-by='.lastTimestamp' -n <ns>

# Check RBAC
k auth can-i create pods --as=jane -n <ns>
k auth can-i '*' '*' --as=system:serviceaccount:<ns>:<sa>

# Find API resources
k api-resources | grep -i ingress
k explain pod.spec.containers.livenessProbe
k explain networkpolicy.spec --recursive

# Node info
k get nodes -o wide
k describe node <name> | grep -A5 Taints
k top nodes
k top pods -n <ns>
```

### Imperative Command Reference

```bash
# Pod
k run nginx --image=nginx
k run busybox --image=busybox --restart=Never --rm -it -- sh

# Deployment
k create deploy app --image=nginx --replicas=3

# Service
k expose deploy app --port=80 --target-port=8080
k expose deploy app --port=80 --type=NodePort

# Job / CronJob
k create job myjob --image=busybox -- echo hello
k create cronjob mycron --image=busybox --schedule="*/5 * * * *" -- echo hello

# Scale
k scale deploy app --replicas=5

# Update image
k set image deploy/app nginx=nginx:1.26

# Taint / Untaint
kubectl taint nodes node1 key=value:NoSchedule
kubectl taint nodes node1 key=value:NoSchedule-

# Label
kubectl label nodes node1 disk=ssd
kubectl label nodes node1 disk-
```

---

## Time Management Rules

| Rule | Why |
|---|---|
| 7 minutes MAX per question | 120 min / ~17 questions = 7 min each |
| Easy wins first | Low-weight questions in 2-3 min, bank time |
| Flag and skip after 5 min stuck | Come back with fresh eyes in pass 2 |
| `kubectl config use-context` EVERY question | Wrong context = 0 points, biggest killer |
| Check namespace EVERY question | Second biggest mistake after wrong context |
| Verify before moving on | `k get`, `k describe` to confirm your work |

---

## Practice Drill (Daily Until Exam)

Run this sequence 5 times each session to build muscle memory:

```bash
# Drill 1: Setup speed (target: under 30 seconds)
export do="--dry-run=client -o yaml"
export now="--force --grace-period=0"
alias kn="kubectl config set-context --current --namespace"

# Drill 2: Generate + edit + apply (target: under 60 seconds)
k create deploy drill --image=nginx --replicas=2 $do > /tmp/drill.yaml
vim /tmp/drill.yaml    # add a label, change replicas
k apply -f /tmp/drill.yaml
k get deploy drill

# Drill 3: Namespace switch + verify (target: under 10 seconds)
kn kube-system
k get pods

# Drill 4: Debug a pod (target: under 30 seconds)
k describe pod <name> | tail -20
k logs <name>
k get events --sort-by='.lastTimestamp'

# Drill 5: Delete + recreate (target: under 15 seconds)
k delete pod <name> $now
k run replacement --image=nginx
```

---

## Sources

- [techiescamp Exam Day Guide](https://github.com/techiescamp/cka-certification-guide/blob/main/EXAM_DAY_GUIDE.md)
- [Sailor.sh CKA Cheat Sheet](https://sailor.sh/blog/cka-kubectl-cheat-sheet/)
- [Satellytes 97% CKA](https://www.satellytes.com/blog/post/how-i-passed-the-cka-exam-with-97-percent/)
- [KodeKloud Exam Tips](https://kodekloud.com/blog/cka-exam-verification-guide/)
- [ExamCert Exam Day Tips 2026](https://www.examcert.app/blog/cka-exam-day-tips-2026/)
- [theplatformlab CKA Guide (89%)](https://github.com/theplatformlab/CKA-Certified-Kubernetes-Administrator)
