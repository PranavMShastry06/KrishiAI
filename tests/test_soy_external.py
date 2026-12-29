"""Synthetic checks for families and conservative soybean replacement decisions."""
import unittest
import numpy as np
from PIL import Image
from ml.soy_groups import groups,signatures


class SoyReviewTests(unittest.TestCase):
    def test_rotations_share_group(self):
        rng = np.random.default_rng(13)
        photo = Image.fromarray(rng.integers(0,256,(21,21),dtype=np.uint8)).resize((500,500))
        records = [dict(id=str(a),**signatures(photo.rotate(a))) for a in (0,45,90,180)]
        self.assertEqual(len(groups(records)),1)

    def test_transitive_matches(self):
        rows = [dict(id=str(i),circle=[i*0x1111111111111111]*8,phash=p,dhash=p)
                for i,p in enumerate([0,31,1023])]
        self.assertEqual(len(groups(rows)),1)

    def test_higher_recall_does_not_override_false_alert(self):
        from ml.soy_candidate import improves
        base = {"macro avg":{"f1-score":.8},"accepted":12,"correct_accepted":12,
                "false_alerts":0,"accepted_damage_correct":5,"damage_only":9,"correct_controls":7}
        trial = dict(base,accepted_damage_correct=6,accepted=13,correct_accepted=13)
        self.assertTrue(improves(dict(baseline=base,candidate=trial)))
        for changes in [dict(false_alerts=1,correct_accepted=12),dict(correct_controls=6),
                        dict(accepted_damage_correct=5),dict(damage_only=8)]:
            self.assertFalse(improves(dict(baseline=base,candidate=dict(trial,**changes))))
