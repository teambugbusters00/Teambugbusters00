"""Offline checks for the safe public-profile discovery and rendering."""
import unittest
from datetime import datetime, timezone
import refresh_public_profile as p


def repo(name, description="", topics=None, **overrides):
    base = {"full_name": f"{p.OWNER}/{name}", "private": False,
            "visibility": "public", "fork": False, "archived": False,
            "description": description, "topics": topics or [],
            "pushed_at": "2027-01-02T18:30:00Z"}
    return dict(base, **overrides)


def event(name, **overrides):
    base = {"type": "PushEvent", "public": True,
            "actor": {"login": p.OWNER}, "repo": {"name": f"{p.OWNER}/{name}"},
            "created_at": "2027-01-02T18:30:00Z", "payload": {"head": "a" * 40}}
    return dict(base, **overrides)


class ProfileTests(unittest.TestCase):
    def test_future_generic_project_no_manual_tag(self):
        future = repo("future-project")
        ordinary = repo("new-app", "A dashboard with user accounts")
        future_readme = "We benchmark a retrieval model against a baseline on a held-out dataset.\nThe evaluation protocol compares ranked evidence."
        rows = p.public_research([future, ordinary], set(), {
            future["full_name"].lower(): future_readme,
            ordinary["full_name"].lower(): "A CRUD application. Run tests to validate forms. User dashboard."
        })
        self.assertEqual([r[1] for r in rows], [future["full_name"]])
        self.assertTrue(rows[0][2].startswith("README: "))

    def test_product_benchmark_mentions_not_research(self):
        product = repo("voice-screen-app")
        product_readme = "Voice screen product for daily use.\n## Install\n" + ("Installation documentation. " * 100)
        product_readme += "\n## Performance\nThe model benchmark measures latency and median results for all providers.\n"
        self.assertEqual(p.public_research([product], set(), {product["full_name"]: product_readme}), [])

    def test_private_fork_archived_sensitive_excluded(self):
        repos = [repo("Astra-research"), repo("client-evaluation"),
                 repo("hidden-research", private=True), repo("fork-benchmark", fork=True),
                 repo("old-research", archived=True), repo("ordinary-project")]
        readmes = {r["full_name"].lower(): "Benchmark model and baseline on a held-out dataset."
                   for r in repos}
        readmes[repos[-1]["full_name"]] += " This is a confidential project."
        self.assertEqual(p.public_research(repos, set(), readmes), [])

    def test_known_curated_preserved_without_readme(self):
        known = repo("known", "A public tool")
        self.assertEqual(len(p.public_research([known], {known["full_name"]}, {})), 1)

    def test_recent_events_private_and_automation_exclusions(self):
        e = [event("benchmark"), event("private", public=False), event("astra"),
             event("archived-now-private"), event(p.OWNER),
             event("benchmark", actor={"login": "dependabot[bot]"}),
             event("benchmark")]
        public = {f"{p.OWNER}/benchmark", f"{p.OWNER}/astra", f"{p.OWNER}/{p.OWNER}"}
        rows = p.public_activity(e, public)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0].strftime("%d %b %Y %H:%M"), "03 Jan 2027 00:00")
        self.assertEqual(rows[0][3], f"https://github.com/{p.OWNER}/benchmark/commit/" + "a" * 40)

    def test_pr_and_issues_links_safe(self):
        e = [event("research", type="PullRequestEvent", payload={"number": 12}),
             event("research", type="IssuesEvent", payload={"issue": {"number": 5, "title": "<script>bad</script>"}})]
        rows = p.public_activity(e, {f"{p.OWNER}/research"})
        self.assertTrue(rows[0][3].endswith("/pull/12"))
        self.assertTrue(rows[1][3].endswith("/issues/5"))
        self.assertNotIn("<script>", str(rows))

    def test_description_escaping_and_sensitive_data(self):
        self.assertEqual(p.clean_description("api key secret: XYZ"), "")
        self.assertEqual(p.clean_description("email me at test@example.org"), "")
        self.assertEqual(p.clean_description("public text | [link]"), "public text &#124; &#91;link&#93;")

    def test_curated_table_unchanged_idempotent(self):
        project = "| [**Project**](https://github.com/teambugbusters00/project) | Verified result. |"
        doc = project + "\n" + p.START + "\nplaceholder\n" + p.END + "\n" + p.RESEARCH_START + "\nplaceholder\n" + p.RESEARCH_END
        now = datetime(2027, 1, 2, 18, 30, tzinfo=timezone.utc)
        updated = p.build(doc, ("10", "4", "2"), [], [], now)
        self.assertTrue(updated.startswith(project))
        self.assertEqual(p.curated_slugs(updated), {"teambugbusters00/project"})
        self.assertEqual(updated, p.build(updated, ("10", "4", "2"), [], [], now))
        self.assertIn("03 Jan 2027", updated)
        with self.assertRaises(ValueError):
            p.replace_block("missing", p.START, p.END, "x")


if __name__ == "__main__":
    unittest.main()
