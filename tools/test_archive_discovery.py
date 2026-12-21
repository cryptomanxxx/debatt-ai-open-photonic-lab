import copy
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch
import unittest

from archive_discovery import candidates, archive_relevant, changed_paths, historical_base_registry, resolve_push_pr, main
from archive_experiment import verify_discovery_integration


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.repo = "owner/repo"
        self.head = "a"*40
        self.pr = {"number":278,"merged":True,"state":"closed",
                   "base":{"ref":"main","repo":{"full_name":self.repo}},
                   "head":{"sha":self.head,"repo":{"full_name":self.repo}}}
        self.run = {"id":1,"head_sha":self.head,"event":"pull_request",
                    "head_repository":{"full_name":self.repo},
                    "path":".github/workflows/experiments.yml",
                    "pull_requests":[{"number":278}],"status":"completed","conclusion":"success"}
        self.artifact = {"id":2,"name":"opa-g-004a","expired":False,"size_in_bytes":100,
                         "digest":"sha256:"+"b"*64,"workflow_run":{"id":1,"head_sha":self.head}}
        self.registry = {"shared":["simulations/meep/opa-fdtd-linux-64.lock.txt"],
                         "experiments":[{"id":"opa-g-004a","artifact":"opa-g-004a",
                            "script":"simulations/graphics/electronic_baseline_v006.py",
                            "deps":["research/OPA-G-004.md","simulations/graphics/*.c",
                                    "results/ci-originals/opa-g-003/workload.csv"]}]}
        self.profiles = {"opa-g-004a":["result.json","results.csv","timings.csv","workload.csv",
                        "workload-manifest.json","environment-lock.txt","installed-packages.json"]}

    def discover(self, pr=None, runs=None, artifacts=None, profiles=None, paths=None, base_registry=None):
        return candidates(self.repo,self.pr if pr is None else pr,
                          [self.run] if runs is None else runs,self.registry,
                          self.profiles if profiles is None else profiles,
                          lambda _: [self.artifact] if artifacts is None else artifacts, paths, base_registry)

    def test_exact_selection(self):
        self.assertEqual(self.discover(),[dict(experiment="opa-g-004a",source_run=1,
            source_artifact=2,source_sha=self.head,files=",".join(self.profiles["opa-g-004a"]))])

    def test_unmerged_and_fork(self):
        for change in ({"merged":False},{"state":"open"},
                       {"head":{"sha":self.head,"repo":{"full_name":"fork/repo"}}},
                       {"base":{"ref":"dev","repo":{"full_name":self.repo}}}):
            with self.assertRaises(ValueError):
                self.discover(pr={**self.pr,**change})

    def test_wrong_run(self):
        for change in ({"head_sha":"c"*40},{"event":"workflow_dispatch"},
                       {"pull_requests":[{"number":279}]},{"path":"other"},
                       {"head_repository":{"full_name":"fork/repo"}}):
            self.assertEqual(self.discover(runs=[{**self.run,**change}]),[])

    def test_empty_pr_association_requires_later_checkout_binding(self):
        for association in ([], None):
            self.assertEqual(self.discover(runs=[{**self.run,"pull_requests":association}]),self.discover())
        without = {k:v for k,v in self.run.items() if k != "pull_requests"}
        self.assertEqual(self.discover(runs=[without]),self.discover())

    def test_newest_failure_not_older_success(self):
        self.assertEqual(self.discover(runs=[self.run,{**self.run,"id":2,"conclusion":"failure"}]),[])

    def test_public_profiles_only(self):
        self.assertEqual(self.discover(profiles={}),[])
        self.assertEqual(self.discover(artifacts=[{**self.artifact,"name":"all-experiment-results"}]),[])
        self.assertEqual(self.discover(artifacts=[{**self.artifact,"expired":True}]),[])

    def test_artifact_origin_and_ambiguity(self):
        for artifacts in ([self.artifact,{**self.artifact,"id":3}],
                          [{**self.artifact,"workflow_run":{"id":9,"head_sha":self.head}}],
                          [{**self.artifact,"digest":None}]):
            with self.assertRaises(ValueError):
                self.discover(artifacts=artifacts)

    def test_profile_injection_and_reserved_names(self):
        for name in ("../escape.txt","x.txt\nSOURCE_SHA=bad","archive-provenance.json","result.json"):
            with self.assertRaises(ValueError):
                self.discover(profiles={"opa-g-004a":self.profiles["opa-g-004a"]+[name]})

    def test_analysis_pr_does_not_publish_regression(self):
        # PR #291 changed docs, including a declared research dependency.
        paths = {"results/opa-g-004a/README.md", "research/OPA-G-004.md",
                 "research/OPA-G-ROADMAP.md", "results/README.md"}
        self.assertEqual(self.discover(paths=paths), [])

    def test_mixed_pr_only_publishes_relevant_experiment(self):
        docs = {"research/OPA-G-004.md", "results/opa-g-004a/README.md"}
        for path in ("simulations/graphics/unrelated.py",
                     "tools/bundle_experiments.py", ".github/workflows/experiments.yml"):
            self.assertEqual(self.discover(paths=docs | {path}), [])
        for path in ("simulations/graphics/electronic_baseline_v006.py",
                     "simulations/graphics/kernel.c",
                     "results/ci-originals/opa-g-003/workload.csv",
                     "simulations/meep/opa-fdtd-linux-64.lock.txt"):
            self.assertEqual(self.discover(paths=docs | {path}), self.discover())

    def test_semantic_registry_changes_only(self):
        paths = {"simulations/experiments.json"}
        base = copy.deepcopy(self.registry)
        self.assertEqual(self.discover(paths=paths, base_registry=base), [])
        base["experiments"].append({"id":"other"})
        self.assertEqual(self.discover(paths=paths, base_registry=base), [])
        base["experiments"][0]["deps"] = []
        self.assertEqual(self.discover(paths=paths, base_registry=base), self.discover())
        self.assertEqual(self.discover(paths=paths, base_registry={"experiments":[]}), self.discover())
        with self.assertRaises(ValueError):
            self.discover(paths=paths)

    def test_paginated_paths_and_renames(self):
        pr = {**self.pr, "changed_files":2}
        pages = [[{"filename":"new.md","status":"renamed","previous_filename":"old.py"}],
                 [{"filename":"results/README.md","status":"modified"}]]
        with patch("archive_discovery.subprocess.check_output", return_value=json.dumps(pages)) as call:
            self.assertEqual(changed_paths(self.repo,pr),{"new.md","old.py","results/README.md"})
            self.assertIn("--paginate",call.call_args.args[0])
        with patch("archive_discovery.subprocess.check_output", return_value=json.dumps(pages[:1])):
            with self.assertRaises(ValueError):
                changed_paths(self.repo,pr)

    def test_historical_registry_base_binding(self):
        paths={"simulations/experiments.json"}
        pr={**self.pr,"merge_commit_sha":"b"*40}
        commit={"sha":"b"*40,"parents":[{"sha":"c"*40},{"sha":self.head}]}
        with patch("archive_experiment.api",return_value=commit), patch(
                "archive_discovery.subprocess.check_output",return_value=json.dumps(self.registry)) as call:
            self.assertEqual(historical_base_registry(self.repo,pr,paths),self.registry)
            self.assertIn("ref="+"c"*40," ".join(call.call_args.args[0]))
        with patch("archive_experiment.api",return_value={**commit,"parents":[{"sha":"c"*40}]}), patch(
                "archive_discovery.subprocess.check_output",return_value=json.dumps(self.registry)):
            self.assertEqual(historical_base_registry(self.repo,pr,paths),self.registry)
        with patch("archive_experiment.api",return_value={**commit,"parents":[{"sha":"c"*40},{"sha":"d"*40}]}):
            with self.assertRaises(ValueError):
                historical_base_registry(self.repo,pr,paths)

    def push_fixture(self):
        before, after = "c"*40, "b"*40
        event = {"ref":"refs/heads/main", "before":before, "after":after,
                 "forced":False, "created":False, "deleted":False}
        pr = copy.deepcopy(self.pr)
        pr["head"]["ref"] = "research/new"
        pr["merge_commit_sha"] = after
        commit = {"sha":after,"parents":[{"sha":before},{"sha":self.head}],
                  "commit":{"tree":{"sha":"d"*40}}}
        return event, pr, commit

    def resolve(self, event, pr, commit, associations=None):
        def api(repo, endpoint):
            return commit if endpoint.startswith("commits/") else pr
        with patch("archive_discovery.api",side_effect=api), patch(
                "archive_experiment.api",side_effect=api), patch(
                "archive_discovery.subprocess.check_output",return_value=json.dumps(
                    [[{"number":pr["number"]}]] if associations is None else associations)), patch(
                "archive_discovery.subprocess.run") as ancestry:
            result = resolve_push_pr(self.repo,event,event["after"])
            if result:
                ancestry.assert_called_once_with(["git","merge-base","--is-ancestor",event["after"],"HEAD"],check=True)
            return result

    def test_push_resolves_exact_merge_or_squash(self):
        event,pr,commit = self.push_fixture()
        self.assertEqual(self.resolve(event,pr,commit),pr)
        commit["parents"] = commit["parents"][:1]
        self.assertEqual(self.resolve(event,pr,commit),pr)

    def test_push_skips_non_integrations(self):
        event,pr,commit = self.push_fixture()
        self.assertIsNone(self.resolve(event,pr,commit,[]))
        for change in ({"forced":True},{"created":True},{"deleted":True},
                       {"ref":"refs/heads/other"},{"before":"e"*40}):
            self.assertIsNone(self.resolve({**event,**change},pr,commit))
        for change in ({"merged":False},{"state":"open"},{"merge_commit_sha":"e"*40},
                       {"head":{**pr["head"],"ref":"archive/scientific/example"}},
                       {"head":{**pr["head"],"repo":{"full_name":"fork/repo"}}}):
            self.assertIsNone(self.resolve(event,{**pr,**change},commit))

    def test_push_rejects_mismatched_sha_and_parent(self):
        event,pr,commit = self.push_fixture()
        with self.assertRaises(ValueError):
            resolve_push_pr(self.repo,event,"e"*40)
        commit["parents"][1]["sha"] = "e"*40
        with self.assertRaises(ValueError):
            self.resolve(event,pr,commit)

    def test_ambiguous_push_rejected(self):
        event,pr,commit = self.push_fixture()
        with patch("archive_discovery.api",side_effect=[commit,pr,{**pr,"number":279}]), patch(
                "archive_discovery.subprocess.check_output",return_value='[[{"number":278},{"number":279}]]'):
            with self.assertRaises(ValueError):
                resolve_push_pr(self.repo,event,event["after"])

    def test_push_without_pr_or_scientific_changes_has_no_archive_inputs(self):
        event,pr,_ = self.push_fixture()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            event_path = root / "event.json"
            event_path.write_text(json.dumps(event))
            output, envfile = root / "output", root / "env"
            env = {"GITHUB_REPOSITORY":self.repo,"GITHUB_EVENT_NAME":"push",
                   "GITHUB_EVENT_PATH":str(event_path),"GITHUB_SHA":event["after"],
                   "GITHUB_OUTPUT":str(output),"GITHUB_ENV":str(envfile),"ARCHIVE_PR":""}
            with patch.dict(os.environ,env,clear=True), patch(
                    "archive_discovery.resolve_push_pr",return_value=None), patch(
                    "archive_discovery.pages") as runs:
                main()
                runs.assert_not_called()
            self.assertEqual(output.read_text(),"found=false\n")
            self.assertFalse(envfile.exists())
            output.unlink()
            real_read = Path.read_text
            def mock_read(path, *args, **kwargs):
                if str(path) == "simulations/experiments.json":
                    return json.dumps(self.registry)
                if str(path) == "tools/archive-public-profiles.json":
                    return json.dumps(self.profiles)
                return real_read(path,*args,**kwargs)
            with patch.dict(os.environ,env,clear=True), patch(
                    "archive_discovery.resolve_push_pr",return_value=pr), patch(
                    "archive_discovery.Path.read_text",autospec=True,side_effect=mock_read), patch(
                    "archive_discovery.changed_paths",return_value={"research/OPA-G-004.md"}), patch(
                    "archive_discovery.pages") as runs:
                main()
                runs.assert_not_called()
            self.assertEqual(output.read_text(),"found=false\n")
            self.assertFalse(envfile.exists())

    def test_squash_requires_exact_tested_tree_and_base(self):
        event,pr,commit = self.push_fixture()
        commit["parents"] = commit["parents"][:1]
        tested = {"parents":[{"sha":event["before"]},{"sha":self.head}],
                  "commit":{"tree":{"sha":"d"*40}}}
        with patch("archive_experiment.api",side_effect=[pr,commit]), patch(
                "archive_experiment.subprocess.run"):
            self.assertEqual(verify_discovery_integration(self.repo,str(pr["number"]),self.head,tested),
                             {"method":"squash","pr":pr["number"],"integrated_commit_sha":event["after"],
                              "executed_tree_equals_integrated_tree":True})
        for altered in ({**tested,"parents":[{"sha":"e"*40},{"sha":self.head}]},
                        {**tested,"commit":{"tree":{"sha":"e"*40}}}):
            with patch("archive_experiment.api",side_effect=[pr,commit]), patch(
                    "archive_experiment.subprocess.run"):
                with self.assertRaises(ValueError):
                    verify_discovery_integration(self.repo,str(pr["number"]),self.head,altered)



if __name__ == "__main__":
    unittest.main()
