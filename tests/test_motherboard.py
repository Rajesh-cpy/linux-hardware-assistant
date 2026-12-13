import unittest

from tools.motherboard import get_motherboard_info


class TestMotherboardDetection(unittest.TestCase):
    """Integration tests for motherboard and RAM-topology detection."""

    @classmethod
    def setUpClass(cls):
        cls.result = get_motherboard_info()

    def test_result_has_success_status(self):
        self.assertEqual(self.result.get("status"), "success")

    def test_environment_is_reported(self):
        self.assertIn(
            self.result.get("environment"),
            ("Windows host via WSL2", "WSL2", "Native Linux", "Linux")
        )

    def test_motherboard_section_exists(self):
        motherboard = self.result.get("motherboard")
        self.assertIsInstance(motherboard, dict)

    def test_motherboard_fields_exist(self):
        motherboard = self.result["motherboard"]

        expected_fields = (
            "manufacturer",
            "model",
            "product",
            "bios_vendor",
            "bios_version",
            "bios_release_date",
            "memory_topology",
        )

        for field in expected_fields:
            with self.subTest(field=field):
                self.assertIn(field, motherboard)

    def test_memory_topology_has_expected_fields(self):
        topology = self.result["motherboard"]["memory_topology"]
        self.assertIsInstance(topology, dict)

        expected_fields = (
            "total_slots",
            "used_slots",
            "free_slots",
            "maximum_supported_capacity",
            "installed_modules",
        )

        for field in expected_fields:
            with self.subTest(field=field):
                self.assertIn(field, topology)

    def test_slot_counts_are_consistent_when_available(self):
        topology = self.result["motherboard"]["memory_topology"]

        total = topology.get("total_slots")
        used = topology.get("used_slots")
        free = topology.get("free_slots")

        if total is None or used is None or free is None:
            self.skipTest("RAM slot information is unavailable on this system.")

        self.assertGreaterEqual(total, 0)
        self.assertGreaterEqual(used, 0)
        self.assertGreaterEqual(free, 0)
        self.assertEqual(total, used + free)

    def test_installed_modules_are_a_list(self):
        modules = self.result["motherboard"]["memory_topology"].get(
            "installed_modules"
        )
        self.assertIsInstance(modules, list)

        for module in modules:
            with self.subTest(module=module):
                self.assertIsInstance(module, dict)
                self.assertIn("location", module)
                self.assertIn("capacity_bytes", module)
                self.assertIn("capacity_gb", module)
                self.assertIn("speed_mhz", module)


if __name__ == "__main__":
    unittest.main(verbosity=2)
