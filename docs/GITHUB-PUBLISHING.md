# Publish a catalog through GitHub

English · [简体中文](GITHUB-PUBLISHING.zh-CN.md)

## Who authorizes publication

Hagency curates and signs its own catalog. An administrator of
[`hagency-org/hagency-app-hub`](https://github.com/hagency-org/hagency-app-hub)
dispatches the [workflow](../.github/workflows/publish-catalog.yml) on `main`.
Both the original and rerun actors must still be admins. Review the immutable
commit and exact SHA-256 using [the admission guide](SUBMITTING.md#8-what-reviewers-check).
The `app-hub-catalog` environment permits only the main branch and disables
administrator bypass. It has no interactive reviewer gate so refreshes can run
unattended. Restrict write access to trusted maintainers. Changes to the
workflow and verification code change this trust boundary.

## Prepare the reviewed candidate

Prepare the [pinned workspace](CODE-WALKTHROUGH.md#2-run-the-right-host). Use a
trusted OctoSense build separately to verify the upstream envelope. The importer
reads only data blobs from a single upstream revision. Select exact releases
with `app.id@version` or the latest offered release with `app.id`. Inspect the
source commit and publication date in `source.json`. Historical imports still
require review for later withdrawals. The command stages a candidate only.

```sh
cargo build --locked --release -p octosense-app-hub
python3 tools/sync_from_octosense.py next-release APP_ID@VERSION \
  --upstream-hub /path/to/trusted/octosense/hub
target/release/hub catalog-prepare --base catalog-v2.json \
  --candidate catalog-candidates/next-release/catalog.json \
  --artifact-root catalog-candidates/next-release \
  --out /tmp/catalog-v2.payload.json
```

For a local upstream checkout, add `--source PATH`. Importing verifies the
upstream catalog, compares index entries and runs the Hagency gate, publisher
continuity and pack checks. The unsigned candidate retains all existing
entries and components in order. Only withdrawals with reasons can change
existing history. Include each new version's exact bundle, pack and index.
The one-time `launch` candidate used `--genesis` with no prior catalog. A missing
or invalid v2 proof cannot bootstrap another history.

## Sign, verify and publish

Commit the reviewed candidate to `main`. Review the actual native receipt,
candidate revision and `payload_sha256`. Re-prepare after a base or UTC date
change. A dry run attests and verifies without publishing. For release, set
`dry_run=false` using the same reviewed values.

```sh
gh workflow run publish-catalog.yml --ref main -f candidate=next-release \
  -f candidate_commit=FULL_COMMIT_SHA -f catalog_sha256=PAYLOAD_SHA256 -f dry_run=true
```

Both jobs check provenance. The signing job rechecks the packet and unchanged
main, attests `catalog-v2.payload.json` with GitHub OIDC and Sigstore, verifies
the envelope natively, then uses a non-force push. Concurrent changes abort
publication. No signing key is stored.

## Weekly refresh and distribution

At 03:00 UTC every Monday, `schedule` takes no candidate or digest inputs.
It verifies the current v2 envelope, increments the sequence and sets today's
UTC date. The signing job independently derives the exact same bytes. All
entries and components remain byte-identical. No artifacts or index updates
are allowed. A same-day or future-dated base stops the run. Monitor failed or
disabled schedules because the 14-day installation limit still applies.

[Pages](../.github/workflows/pages.yml) builds from main after a successful
publication, a distribution change or manual dispatch. It includes the site,
catalog and offered packs plus their matching assets. The custom domain
`apphub.hagency.org` needs a DNS-only CNAME to `hagency-org.github.io` and
the same domain configured on Pages. Use the
[project site](https://hagency-org.github.io/hagency-app-hub/) pending DNS.

## What Hagency verifies

The verifier checks the payload digest, Sigstore chain and transparency evidence,
issuer, public repository ID `1516915385`, owner ID `264587974`, GitHub-hosted
runner and `app-hub-catalog` environment. It requires
`https://github.com/hagency-org/hagency-app-hub/.github/workflows/publish-catalog.yml@refs/heads/main`.
Certificate trigger and signed SLSA event must match and be either
`workflow_dispatch` or `schedule`. Hosts must isolate the v2 cache per catalog
identity. A URL override does not switch identities or enable legacy fallback.

## Validation

[Sequence 1](https://github.com/hagency-org/hagency-app-hub/actions/runs/52569805273)
was published in [0e65df0](https://github.com/hagency-org/hagency-app-hub/commit/0e65df0fdee193eea49d0fc9df624fee2a4f0fc9).
Its approved payload SHA-256 is `ec16c631f90bbb78d5d71fa69026d089b96afe623af5354ff81d6a60fb1563d1`.
Run `target/release/hub catalog-verify catalog-v2.json` and
`python3 -m unittest discover -s tools`. Catalog checks do not test provider
sign-in or live account operations.
