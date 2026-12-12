# Live Biz Demos — Build & Verification Handover

## Built Systems & Modules
- **Drive & Shine Flagship (`flagship/src/App.jsx`, `flagship/src/modules/CinemaModules.jsx`):** Multi-world view switcher, scroll-pinned optical scan, and interactive bay configurator for Balitikuri / Bankra, Howrah (`6292070697`).
- **GBP & Social Automation (`.github/workflows/gbp-rank-tracker.yml`, `.github/workflows/social-approval-queue.yml`):** Automated rank/report logging (`state/gbp-rank-report.md`) and daily approval-gated social/GBP drafts (`state/social-approval-queue.md`).
- **Packnova (`packnova/studio-spec.json`, `packnova/quote-engine.js`):** Kolkata B2B jewellery packaging spec and MOQ/INR WhatsApp quote helper.
- **AFT WIRE & Client Factory (`aft-wire/src/App.jsx`, `aft-wire/client-pitch.md`, `.github/workflows/client-factory.yml`, `clients/shared/seo-schema.js`, `clients/shared/scope-guard.js`):** Lead/quote/booking flow for AFT WIRE (`08910684070`, Tikiapara, Howrah), parameterized client generator, schema helper, and milestone/revision guardrails.

## End Verification Checklist (Run Once Everything Is Complete)
1. Run `Autonomous QA Test Agent` in GitHub Actions and check `state/qa-agent-report.md` for live HTTP 200 and asset checks.
2. Open `/flagship/` and `/aft-wire/` on mobile Chrome to verify layout, pricing/quantity updates, call links, and WhatsApp pre-filled links.
3. Confirm milestone terms (`₹50,000` advance and `2` revision rounds per milestone) are clear before extra scope work.
