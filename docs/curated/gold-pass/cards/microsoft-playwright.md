# microsoft/playwright — e2e
🎯 **Verdict: ADOPT — Browser verification standard; smoke tests catch render regressions.**
- **Pin:** Apache-2.0 · 102,701 · 2026-12-17
- **Architecture fit:** Verifier≠builder made mechanical: screenshots + assertions in CI/local.
- **Snippet:** `await expect(page).toHaveTitle(/Sesh/)`
- **Risks:** Browser binaries heavy; pin version.
- **Revisit trigger:** license/maintenance change or a lighter in-class replacement proves out.
