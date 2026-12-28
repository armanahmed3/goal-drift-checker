import json, os, unittest
from goal_drift_checker import audit_goal, main
FIXTURE=os.path.join(os.path.dirname(__file__),"fixtures","clinic-agent-goal.json")
HEALTHY={"as_of":"2026-12-28","goal":"Launch AI receptionist for dental clinics booking appointments",
 "current_focus":"Dental clinics receptionist booking appointments pilot",
 "success_metric":"3 paying clinics","kill_criteria":"Stop if no paying clinic by March",
 "review_date":"2027-01-15",
 "checkpoints":[{"name":"Demo","due":"2026-12-20","status":"done","evidence":"demo link"}],
 "assumptions":[{"text":"Clinics use WhatsApp","last_checked":"2026-12-20"}]}
class GoalDriftCheckerTests(unittest.TestCase):
    def fixture(self):
        with open(FIXTURE,encoding="utf-8") as fh: return json.load(fh)
    def test_fixture_lost_28(self):
        r=audit_goal(self.fixture())
        self.assertEqual((r["verdict"],r["score"]),("LOST",28))
        self.assertEqual(len(r["overdue"]),2); self.assertEqual(len(r["stale_assumptions"]),1)
        self.assertEqual(r["goal_focus_overlap"],0)
    def test_healthy_plan_on_track(self):
        r=audit_goal(HEALTHY); self.assertEqual(r["verdict"],"ON TRACK"); self.assertEqual(r["flags"],[])
    def test_no_checkpoints_flagged(self):
        r=audit_goal(dict(HEALTHY,checkpoints=[]))
        self.assertTrue(any("no checkpoints" in f for f in r["flags"]))
    def test_overdue_checkpoint_flagged(self):
        r=audit_goal(dict(HEALTHY,checkpoints=[{"name":"Demo","due":"2026-12-01","status":"in progress"}]))
        self.assertEqual(r["overdue"],["Demo"])
    def test_done_without_evidence_flagged(self):
        r=audit_goal(dict(HEALTHY,checkpoints=[{"name":"Demo","due":"2026-12-20","status":"done"}]))
        self.assertTrue(any("no evidence" in f for f in r["flags"]))
    def test_stale_assumption_flagged(self):
        r=audit_goal(dict(HEALTHY,assumptions=[{"text":"Old belief","last_checked":"2026-09-01"}]))
        self.assertEqual(r["stale_assumptions"],["Old belief"])
    def test_missing_kill_criteria_flagged(self):
        r=audit_goal(dict(HEALTHY,kill_criteria=""))
        self.assertTrue(any("kill criteria" in f for f in r["flags"]))
    def test_past_review_date_flagged(self):
        r=audit_goal(dict(HEALTHY,review_date="2026-12-01"))
        self.assertTrue(any("review date" in f for f in r["flags"]))
    def test_missing_review_and_metric_flagged(self):
        r=audit_goal(dict(HEALTHY,review_date="",success_metric=""))
        self.assertTrue(any("no review date" in f for f in r["flags"]))
        self.assertTrue(any("success metric" in f for f in r["flags"]))
    def test_drifted_focus_flagged(self):
        r=audit_goal(dict(HEALTHY,current_focus="Editing viral videos for sponsors",activities=[]))
        self.assertTrue(any("drift" in f for f in r["flags"]))
    def test_empty_plan_lost(self):
        self.assertEqual(audit_goal({})["verdict"],"LOST")
    def test_main_exit_code_lost(self):
        self.assertEqual(main([FIXTURE]),2)
if __name__=="__main__": unittest.main()
