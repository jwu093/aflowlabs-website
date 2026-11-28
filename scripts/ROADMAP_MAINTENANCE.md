# Aflow Read public roadmap

`data/aflow-read-roadmap.json` is the single public feature/status/review-date authority. `aflow-read/roadmap/index.html` is generated output, committed because the existing GitHub Pages branch-root pipeline publishes static HTML. Roadmap content is rendered at build time. The only client script is the classified local navigation enhancement; it has no network, storage, telemetry or account behavior. The compact roadmap overview uses the same sections, feature IDs, statuses and release objects as the detailed cards. No new service, package manager or hosting workflow is required.

After a genuine approved content review, edit the JSON explicitly, then run:

    python3 -B scripts/build-site.py --release-evidence "$release_evidence"
    python3 -B scripts/build-site.py --check --release-evidence "$release_evidence"
    python3 -B scripts/check-roadmap.py --release-evidence "$release_evidence"

The renderer never assigns today’s date. Run checks during every website build/review before commit. Do not hand-edit independent feature statuses into other HTML pages.

The four public feature statuses are `available`, `up-next`, `planned`, `exploring`. While no public release has been accepted, `Available Now` honestly shows a separate prelaunch foundation preview, not features marked publicly available. To promote an item, record actual accepted public-release provenance in the canonical ledger and supply its matching evidence JSON to `--release-evidence PATH`. A development milestone or TestFlight upload cannot satisfy the gate. When public availability is established, pass the same `--release-evidence PATH` to `scripts/check-roadmap.py` and to the renderer’s `--check` invocation. The evidence must state `publicReleaseAccepted:true` and match the published version, releasedOn and App Store URL; each promoted item must name that released version. Keep internal ledger paths and engineering details out of the public JSON.

At public promotion, review `publication.availableFormats` against the released app. The product format line and roadmap overview derive from it. The existing build also regenerates version-bound product SoftwareApplication data and the sitemap from the maintained canonical pages. Check the public product, roadmap, support, privacy, screenshots, search and sharing metadata, and discovery endpoints when affected. Preserve the original app icon and screenshots when creating smaller web derivatives.

The optional `publication.submittedForReview` notice is rendered from the same JSON on the product page and roadmap. Use the marketing version and approved reader-facing copy after confirmed App Review submission. Keep the submitted update separate from `available` and keep the existing release evidence gate when promoting features. Clear the notice when promoting that version to the accepted public release.

Canonical owner procedure: `/Volumes/Lacie 2TB/AflowDevelopment/DevelopmentLedger/WEBSITE_MAINTENANCE.md`. Public releases require website-impact review, approved changes, preserved commit/rollback and independent live HTTPS verification. Internal acceptance triggers review only. Monthly review is genuine work, not an automatically refreshed date. Keep technical planning separately in the internal Development Ledger.

Shared navigation is generated from `data/site-navigation.json`. Company navigation and product navigation have separate scopes. Run the full static-site build/check for shared shell changes. Keep DwellCheck policy bodies and Aflow Read privacy text unchanged unless a separately reviewed content change is authorized. Support instructions must use controls verified in the publicly available app. Purchase-help instructions require final App Store configuration verification. Never update the roadmap date merely for a layout change.
