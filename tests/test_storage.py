import unittest

from night_porter.storage import initialize, register, verify_and_receipt


class StorageTests(unittest.TestCase):
    def test_registration_is_idempotent_and_independently_receipted(self):
        initialize()
        run_id = "np-0000000000"
        register(run_id, "Synthetic Test", f"{run_id}@example.test")
        register(run_id, "Synthetic Test", f"{run_id}@example.test")
        receipt = verify_and_receipt(run_id)
        self.assertEqual(receipt["count"], 1)
        self.assertTrue(receipt["digest"])

