import unittest
from ml.audit import split


class ReviewTests(unittest.TestCase):
    def test_groups_and_duplicates(self):
        rows = [dict(path=str(i), crop="rice", pixels=f"{label}{i}", group=str(i),
                     label=label, pest="example" if label=="damage" else "")
                for label in ["healthy","non_insect","damage"] for i in range(60)]
        data = split(rows + rows[:1])
        self.assertEqual(len(rows), len(data))
        self.assertEqual(len({(r["group"],r["split"]) for r in data}),60)
        with self.assertRaises(ValueError):
            split(rows+[dict(rows[0],group="other")])
        with self.assertRaises(ValueError):
            split(rows[:60])
