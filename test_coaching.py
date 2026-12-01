import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from client import Client
from client_manager import ClientManager
from coaching import CoachingPlanManager
from progress import ProgressTracker


class CoachingTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'clients.json'
        self.manager = ClientManager(self.path)
        self.plans = CoachingPlanManager()
        self.progress = ProgressTracker()

    def add(self, client_id='1', name='Alex'):
        return self.manager.add_client(client_id, name, 25, 'Fitness', 75)

    def test_add_client(self):
        self.add()
        self.assertEqual(self.manager.get_client('1').name, 'Alex')

    def test_delete_client(self):
        self.add()
        self.assertTrue(self.manager.remove_client('1'))
        self.assertIsNone(self.manager.get_client('1'))
        self.assertFalse(self.manager.remove_client('1'))

    def test_search(self):
        self.add()
        self.assertEqual(len(self.manager.search_clients('aLe')), 1)
        self.assertEqual(self.manager.search_clients('missing'), [])

    def test_sort(self):
        for i, name in enumerate(['Zoe', 'alex', 'Ben']):
            self.add(str(i), name)
        self.assertEqual([c.name for c in self.manager.sort_clients_by_name()], ['alex', 'Ben', 'Zoe'])

    def test_empty_structures(self):
        self.assertEqual(self.manager.list_clients(), [])
        self.assertEqual(self.manager.search_clients(''), [])
        self.assertEqual(self.manager.sort_clients_by_name(), [])
        self.assertIsNone(self.plans.get_plan('1'))
        self.assertEqual(self.progress.get_entries('1'), [])

    def test_duplicate_id(self):
        self.add()
        with self.assertRaises(ValueError):
            self.add()

    def test_invalid_client_values(self):
        for age, weight in [(0, 75), (25, 0), (-1, 75), (None, 75), (25, 'abc')]:
            with self.subTest(age=age, weight=weight):
                with self.assertRaises((ValueError, TypeError)):
                    self.manager.add_client('1', 'Alex', age, 'Fitness', weight)

    def test_blank_name(self):
        with self.assertRaises(ValueError):
            self.add(name='')

    def test_null_name(self):
        with self.assertRaises((ValueError, TypeError)):
            self.add(name=None)

    def test_plan(self):
        self.plans.assign_plan('1', 'Strength', 2500, 150)
        self.assertEqual(self.plans.get_plan('1')['calories'], 2500)
        self.plans.remove_plan('1')
        self.assertIsNone(self.plans.get_plan('1'))

    def test_invalid_plan(self):
        with self.assertRaises(ValueError):
            self.plans.assign_plan('1', 'Strength', 0, 150)

    def test_progress(self):
        self.progress.add_entry('1', 74, 'Improved')
        self.assertEqual(self.progress.get_entries('1')[0]['weight'], 74)
        self.progress.remove_entries('1')
        self.assertEqual(self.progress.get_entries('1'), [])

    def test_invalid_progress(self):
        for weight in [0, -1, None, 'abc']:
            with self.subTest(weight=weight):
                with self.assertRaises((ValueError, TypeError)):
                    self.progress.add_entry('1', weight)

    def test_nonfinite_weight(self):
        with self.assertRaises(ValueError):
            self.progress.add_entry('1', float('nan'))

    def test_persistence(self):
        self.add()
        self.assertEqual(ClientManager(self.path).get_client('1').name, 'Alex')

    def test_large_integer(self):
        value = 2 ** 80
        self.plans.assign_plan('1', 'Synthetic test', value, 150)
        self.assertEqual(self.plans.get_plan('1')['calories'], value)

    def test_large_dataset(self):
        # Populate memory directly to isolate search/sort from JSON disk writes.
        n = 10000
        self.manager.clients = {str(i): Client(i, f'Client {i:05d}', 25, 'Fitness', 75)
                                for i in reversed(range(n))}
        self.assertEqual(len(self.manager.search_clients('Client')), n)
        self.assertEqual(len(self.manager.search_clients('Client 00001')), 1)
        ordered = self.manager.sort_clients_by_name()
        self.assertEqual([c.name for c in ordered], sorted(c.name for c in ordered))
        self.assertEqual(len(ordered), n)


if __name__ == '__main__':
    unittest.main(verbosity=2)
