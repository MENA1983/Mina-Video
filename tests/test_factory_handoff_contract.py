import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FactoryHandoffContractTests(unittest.TestCase):
    def test_factory_dispatch_envelope_is_explicit(self):
        contract = json.loads((ROOT / "video-runner" / "dispatch-contract.json").read_text())
        self.assertEqual(contract["schema"], "mina-video-dispatch/v1")
        self.assertEqual(contract["event_type"], "render-video")
        self.assertEqual(contract["client_payload"]["manifest"], "external-video/v1 object")
        self.assertEqual(contract["client_payload"]["manifest_sha256"], "sha256 hex")

    def test_runner_requires_external_video_schema_and_safe_job_id(self):
        workflow = (ROOT / ".github" / "workflows" / "external-video-render.yml").read_text()
        renderer = (ROOT / "video-runner" / "render.py").read_text()
        self.assertIn("external-video/v1", workflow)
        self.assertRegex(workflow, r"re\.fullmatch\(r'\[A-Za-z0-9\._-\]\{1,80\}',job\)")
        self.assertIn("manifest sha256 mismatch", workflow)
        self.assertIn("manifest.get('schema')!='external-video/v1'", renderer)
        self.assertIn("scenes must contain 1..20 items", renderer)

    def test_factory_handoff_provenance_is_not_optional(self):
        workflow = (ROOT / ".github" / "workflows" / "external-video-render.yml").read_text()
        self.assertIn("Manifest SHA-256:", workflow)
        self.assertIn("MP4 SHA-256:", workflow)
        self.assertIn("Workflow Run:", workflow)
        self.assertIn("gh attestation verify output.mp4", workflow)

    def test_render_dispatch_does_not_gain_factory_secrets_or_publishing_tokens(self):
        workflow = (ROOT / ".github" / "workflows" / "external-video-render.yml").read_text()
        renderer = (ROOT / "video-runner" / "render.py").read_text()
        for forbidden in (
            "MINA_TRADING_API_KEY",
            "MINA_TRADING_SECRET",
            "YOUTUBE_OAUTH_TOKEN",
            "FACEBOOK_ACCESS_TOKEN",
        ):
            self.assertNotIn(forbidden, workflow + renderer)

    def test_deterministic_release_and_collision_guard_remain_enforced(self):
        workflow = (ROOT / ".github" / "workflows" / "external-video-render.yml").read_text()
        self.assertIn("mina-video-${{", workflow)
        self.assertIn("duplicate_guard", workflow)
        self.assertIn("Deterministic release tag collision", workflow)
        self.assertIn("steps.duplicate_guard.outputs.exists", workflow)


if __name__ == "__main__":
    unittest.main()
