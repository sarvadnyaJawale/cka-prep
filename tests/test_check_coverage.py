import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from check_coverage import parse_domain_file, check_full_coverage, CKA_CURRICULUM


class TestCkaCurriculum(unittest.TestCase):

    def test_curriculum_has_five_domains(self):
        self.assertEqual(len(CKA_CURRICULUM), 5)

    def test_curriculum_domains_match_official(self):
        expected = {
            "Storage",
            "Troubleshooting",
            "Workloads & Scheduling",
            "Cluster Architecture, Installation & Configuration",
            "Services & Networking",
        }
        self.assertEqual(set(CKA_CURRICULUM.keys()), expected)

    def test_storage_has_three_competencies(self):
        self.assertEqual(len(CKA_CURRICULUM["Storage"]), 3)

    def test_troubleshooting_has_five_competencies(self):
        self.assertEqual(len(CKA_CURRICULUM["Troubleshooting"]), 5)


class TestParseDomainFile(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def test_extracts_competency_and_links(self):
        md = Path(self.tmp) / "storage.md"
        md.write_text(
            "# Storage (10%)\n\n"
            "## Implement storage classes and dynamic volume provisioning\n\n"
            "- [StorageClass Docs](https://kubernetes.io/docs/concepts/storage/storage-classes/)\n"
            "- [Dynamic Provisioning](https://kubernetes.io/docs/concepts/storage/dynamic-provisioning/)\n"
        )
        result = parse_domain_file(md)
        self.assertIn("Implement storage classes and dynamic volume provisioning", result)
        self.assertEqual(len(result["Implement storage classes and dynamic volume provisioning"]), 2)

    def test_returns_empty_links_for_competency_without_links(self):
        md = Path(self.tmp) / "storage.md"
        md.write_text(
            "# Storage (10%)\n\n"
            "## Implement storage classes and dynamic volume provisioning\n\n"
            "TODO: add links\n"
        )
        result = parse_domain_file(md)
        self.assertIn("Implement storage classes and dynamic volume provisioning", result)
        self.assertEqual(len(result["Implement storage classes and dynamic volume provisioning"]), 0)

    def test_extracts_only_kubernetes_io_links_as_exam_links(self):
        md = Path(self.tmp) / "storage.md"
        md.write_text(
            "# Storage (10%)\n\n"
            "## Manage persistent volumes and persistent volume claims\n\n"
            "### Exam-Allowed Docs\n"
            "- [PV Docs](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)\n\n"
            "### Learning Resources\n"
            "- [KodeKloud PV Lab](https://kodekloud.com/pv-lab)\n"
        )
        result = parse_domain_file(md)
        links = result["Manage persistent volumes and persistent volume claims"]
        k8s_links = [l for l in links if "kubernetes.io" in l]
        self.assertEqual(len(k8s_links), 1)


class TestCheckFullCoverage(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.domains_dir = Path(self.tmp) / "domains"
        self.domains_dir.mkdir()

    def _write_domain(self, filename, content):
        (self.domains_dir / filename).write_text(content)

    def test_reports_missing_domain_files(self):
        report = check_full_coverage(self.domains_dir)
        self.assertFalse(report["complete"])
        self.assertTrue(len(report["missing_files"]) > 0)

    def test_reports_competencies_without_k8s_links(self):
        self._write_domain("storage.md",
            "# Storage (10%)\n\n"
            "## Implement storage classes and dynamic volume provisioning\n\n"
            "- [StorageClass](https://kubernetes.io/docs/concepts/storage/storage-classes/)\n\n"
            "## Configure volume types, access modes and reclaim policies\n\n"
            "TODO\n\n"
            "## Manage persistent volumes and persistent volume claims\n\n"
            "- [PV](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)\n"
        )
        report = check_full_coverage(self.domains_dir)
        gaps = report["gaps"]
        storage_gaps = [g for g in gaps if g["domain"] == "Storage"]
        self.assertEqual(len(storage_gaps), 1)
        self.assertIn("Configure volume types", storage_gaps[0]["competency"])

    def test_complete_when_all_competencies_have_k8s_links(self):
        self._write_domain("storage.md",
            "# Storage (10%)\n\n"
            "## Implement storage classes and dynamic volume provisioning\n\n"
            "- [SC](https://kubernetes.io/docs/concepts/storage/storage-classes/)\n\n"
            "## Configure volume types, access modes and reclaim policies\n\n"
            "- [AMs](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#access-modes)\n\n"
            "## Manage persistent volumes and persistent volume claims\n\n"
            "- [PV](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)\n"
        )
        self._write_domain("troubleshooting.md",
            "# Troubleshooting (30%)\n\n"
            + "\n\n".join(
                f"## {c}\n\n- [link](https://kubernetes.io/docs/tasks/debug/)\n"
                for c in CKA_CURRICULUM["Troubleshooting"]
            )
        )
        self._write_domain("workloads-and-scheduling.md",
            "# Workloads & Scheduling (15%)\n\n"
            + "\n\n".join(
                f"## {c}\n\n- [link](https://kubernetes.io/docs/concepts/workloads/)\n"
                for c in CKA_CURRICULUM["Workloads & Scheduling"]
            )
        )
        self._write_domain("cluster-architecture.md",
            "# Cluster Architecture, Installation & Configuration (25%)\n\n"
            + "\n\n".join(
                f"## {c}\n\n- [link](https://kubernetes.io/docs/setup/)\n"
                for c in CKA_CURRICULUM["Cluster Architecture, Installation & Configuration"]
            )
        )
        self._write_domain("services-and-networking.md",
            "# Services & Networking (20%)\n\n"
            + "\n\n".join(
                f"## {c}\n\n- [link](https://kubernetes.io/docs/concepts/services-networking/)\n"
                for c in CKA_CURRICULUM["Services & Networking"]
            )
        )
        report = check_full_coverage(self.domains_dir)
        self.assertTrue(report["complete"], f"Gaps: {report.get('gaps')}")
        self.assertEqual(len(report["gaps"]), 0)


if __name__ == "__main__":
    unittest.main()
