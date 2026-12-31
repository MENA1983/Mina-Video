from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class FactoryDispatchSecurityTests(unittest.TestCase):
    def test_repository_dispatch_and_manual_render_are_owner_only(self):
        workflow = (ROOT / ".github" / "workflows" / "external-video-render.yml").read_text()
        self.assertIn("Enforce owner-only render trigger", workflow)
        self.assertIn("github.event.sender.login", workflow)
        self.assertIn("github.event.action", workflow)
        self.assertIn('!= "MENA1983"', workflow)
        self.assertIn("only the repository owner may trigger renders", workflow)

    def test_production_render_requires_explicit_asset_host_allowlist(self):
        workflow = (ROOT / ".github" / "workflows" / "external-video-render.yml").read_text()
        renderer = (ROOT / "video-runner" / "render.py").read_text()
        self.assertIn("MINA_VIDEO_ALLOWED_HOSTS", workflow)
        self.assertIn("Require explicit production asset host allowlist", workflow)
        self.assertIn("production asset downloads are fail-closed", renderer)
        self.assertIn("approved_asset_url", renderer)

    def test_dispatch_security_does_not_embed_factory_or_publishing_tokens(self):
        workflow = (ROOT / ".github" / "workflows" / "external-video-render.yml").read_text()
        for forbidden in (
            "MINA_VIDEO_GITHUB_TOKEN",
            "FACTORY_ACTIONS_TOKEN",
            "YOUTUBE_OAUTH_TOKEN",
            "FACEBOOK_ACCESS_TOKEN",
        ):
            self.assertNotIn(forbidden, workflow)


if __name__ == "__main__":
    unittest.main()
