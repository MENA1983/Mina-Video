# Factory render bridge setup

## Owner-only trigger

The external render workflow accepts only:

- `repository_dispatch` with action `render-video` sent by GitHub user
  `MENA1983`; or
- `workflow_dispatch` initiated by `MENA1983`.

The GitHub credential used by Factory dispatch must therefore belong to the
repository owner. Other collaborators cannot trigger render releases through
this workflow.

## Required asset host variable

Set the repository Actions variable `MINA_VIDEO_ALLOWED_HOSTS` to a
comma-separated allowlist of exact HTTPS hostnames (and optional ports) from
which approved render assets may be downloaded. Include only trusted asset
hosts that the owner controls or has explicitly approved. Do not use wildcard
domains.

The renderer checks every asset URL, every redirect, DNS resolution, and
private/reserved IP ranges. Rendering fails closed when the allowlist is empty
or a URL resolves outside the approved public hosts.

## Factory credential

In the private `MENA1983/ai-viral-content-factory` repository, configure the
Actions secret `MINA_VIDEO_GITHUB_TOKEN` using a fine-grained token restricted
to `MENA1983/Mina-Video` with:

- Contents: read and write (to send repository_dispatch and read release data)
- Actions: read (to reconcile authoritative workflow runs and jobs)

The token is used only at runtime by the Factory bridge. It is never placed in
the render manifest or written to workflow output.

## Safety boundary

A successful repository_dispatch response means only that GitHub accepted the
event. Factory must reconcile the deterministic release, exact manifest hash,
MP4 asset digest, workflow run identity, and signed artifact attestation before
marking a job RENDERED. Ambiguous dispatch results remain UNKNOWN and must be
reconciled before retry. No social or public channel publishing is performed by
this renderer.
