# Hagency App Hub

English · [简体中文](README.zh-CN.md)

[App Hub](https://apphub.hagency.org/) · [Signed catalog](https://apphub.hagency.org/catalog-v2.json) · [GitHub Pages mirror](https://hagency-org.github.io/hagency-app-hub/)

Hagency independently curates apps for work and everyday life. We share
the `octosense-app-contract` format, release bundles and GitHub publisher
proofs with [OctoSense App Hub](https://github.com/OctoSense-org/OctoSense-App-Hub).
Each ecosystem approves and signs its own catalog. Moving a bundle preserves
its publisher identity and does not grant it access to accounts or host APIs.

## Apps

These four apps are listed for macOS and require no Hub agent profile.

- **SkyPulse 0.1.0** — Search for cities and check hourly weather and seven-day forecasts.
- **WanderAtlas 0.1.0** — Plan daily itineraries, check off packing lists and convert currencies.
- **AuraFlow 0.1.0** — Track hydration and mood offline and follow guided breathing exercises.
- **Paris Lumiere 0.1.0** — Explore Paris neighborhoods, walking routes and useful French phrases.

GitHub Notes 0.2.2, Google Calendar 0.2.1, Inbox Assistant 0.2.1 and Repo Radar
0.1.2 remain in the catalog. They require a host that supports Hub agent profiles.
Availability depends on the signed catalog and host compatibility.

## Download a compatible host

Use a Hagency host configured for this repository's GitHub identity and an
independent v2 cache. Changing the URL alone cannot switch trust between
ecosystems. Previous OctoSense releases trust the upstream catalog.

## Repository layout

- `catalog-v2.json` carries the exact signed payload and offline Sigstore proof.
- `index/` records admitted releases. `artifacts/` contains bundles and delivery packs.
- `catalog-candidates/` holds review inputs. Pages publishes distribution files only.
- [First app](docs/FIRST-APP.md) · [Submission](docs/SUBMITTING.md) · [Contract and admission](docs/PUBLISHING.md)

## Build and test

Prepare the pinned sibling checkouts described in the [code walkthrough](docs/CODE-WALKTHROUGH.md#2-run-the-right-host).

```sh
python3 -m unittest discover -s tools
cargo test --locked -p octosense-app-contract -p octosense-app-policy -p octosense-app-hub
cargo build --locked --release -p octosense-app-hub
target/release/hub catalog-verify catalog-v2.json
```

## How the Hub publishes an app

[Publication guide](docs/GITHUB-PUBLISHING.md) covers cross-hub import,
review and signing. Admin dispatch binds the exact candidate commit and SHA-256.
Every Monday at 03:00 UTC the protected workflow can renew the verified
catalog date and increment its sequence. The 14-day installation limit stays in force.

## Trust anchor

Only `hagency-org/hagency-app-hub` (repository ID `1516915385`, owner ID
`264587974`) on `main`, using `publish-catalog.yml` and the `app-hub-catalog`
environment, can issue the Hagency catalog. The verifier requires the same
permitted event in the certificate and signed predicate. No legacy fallback.

## Code walkthrough

The [toolchain](docs/CODE-WALKTHROUGH.md) derives from
[OctoSense revision c4799b8](https://github.com/OctoSense-org/OctoSense-App-Hub/tree/c4799b89c223292408d5a47121facf7299730276).
Its Rust crates use [Apache-2.0](LICENSE). Historical evidence and host
guides refer to the upstream implementation. Applications retain their publishers' terms.
