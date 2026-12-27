# Dig Deeper

A personal Bible study reference app: ask "What does the Bible say about…" and get Old and New Testament passages with a plain summary, Matthew Henry's commentary under each passage, cross-references, and links that open the verse in the Olive Tree app.

- One page (`index.html`), hand-written topic guides (`topics.js`) and Bible data in `data/`. No server, no accounts. Binder, notes and settings stay in the browser on each device.
- `data/b/` Berean Standard Bible text, `data/m/` Matthew Henry's Concise Commentary, `data/x/` Treasury of Scripture Knowledge cross-references, `data/naves.json` Nave's Topical Bible. All public domain; the BSB text and TSK arrangement come from CrossReferences.org (CC0).
- NASB links open Bible Gateway. NASB® is a registered trademark of The Lockman Foundation.
- Olive Tree links use Olive Tree's own URL scheme (`olivetree://bible/<book>.<chapter>.<verse>`).
- Rebuild data: `python3 -I tools/build_data.py <downloads> data` (see the script for sources).
