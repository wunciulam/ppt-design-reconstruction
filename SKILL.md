---
name: ppt-design-reconstruction
description: Reconstruct AI-generated slide images, screenshots, PDFs or existing slide decks into editable PowerPoint (.pptx), preserving content and visual intent while normalizing inconsistent typography and layout. Also use to audit editable PPT reconstructions. Not for designing a deck from scratch.
---

# Editable slide reconstruction

A successful reconstruction is usable as a slide, not just recognizable as an image. Preserve the source meaning and essential visual design, but rebuild the underlying information hierarchy before drawing objects.

## 1. Establish the source and scope
- Use the latest user-edited source; inventory slide order, text, numbers, units, notes, relationships, original assets and media. Never restore intentionally removed pages or silently rewrite copy.
- Identify the requested mode: faithful reconstruction (default), or reconstruction plus authorized visual normalization. Use the source deck/brand rules for colors, layout and actual font choices. Chinese personal preference example: Microsoft YaHei, default tracking, even whole-point font sizes, 2 pt increments. This is not a universal brand requirement.
- Scan the complete deck and classify slide archetypes (cover, section, standard content, data, diagram, closing). Choose a representative standard slide, a dense slide and a complex visual slide. For a short deck, use the available archetypes.

## 2. Build the design contract before editing
- Define a small reusable typography system by semantic role (page title, subtitle, section heading, sequence, body, caption, key metric, unit); consistent size, weight, color and baseline for equivalent roles. Use visual hierarchy via size, weight and light/dark contrast, not random per-box adjustments.
- Define grid, margins, group spacing, line spacing, alignment and recurring layout positions. Distinguish related groups through proximity, spacing and meaningful visual contrast instead of adding gratuitous divider lines.
- Record this contract and an object-role manifest for the deck. See [references/design-contract.md](references/design-contract.md). Preserve intentional variations (e.g., cover title), but document them.
- Extract and classify recurring source colors (primary brand, secondary, accents, backgrounds, text hierarchy, and semantic/chart colors) across source images. Use the approved palette as native PowerPoint theme colors, not just disconnected RGB values. Follow [references/color-system.md](references/color-system.md) to sample, map, install, and verify the 12 theme slots.
- Reconstruct representative slides and render them against source. Resolve layout and typography mismatches before repeating the method across the deck.

## 3. Reconstruct semantic objects
- Transcribe source content exactly unless asked to edit. A natural paragraph belongs to one native text box; use runs for emphasis and soft wraps for visual line breaks, not separate boxes per line or word. Set default tracking; give boxes room to grow. Avoid squeeze-to-fit, fractional font sizes when the contract forbids them, and clipping.
- Rebuild simple shapes, connectors, tables and actual charts as native objects when fidelity is adequate. Preserve logical relationships, chart data and labels.
- Reuse original screenshots, complex effects, illustrations, device mockups and brand graphics as separate high-quality assets if native approximation would degrade them. Retain existing animation targets, media relationships, GIFs and videos. Do not flatten a whole slide or bake editable text into retained artwork. If separation is impossible, flag exactly what remains non-editable; never claim total editability.
- Respect relative sizes, natural alignment, clear space and image proportions. Use clean transparent edges and avoid duplicated objects, mismatched shadows or arbitrary reconstruction of unclear assets.

## 4. Verify the whole deck, not only corrected examples
- Reopen the editable output and check its native theme palette. Select a color from the editor theme picker on a test shape or text box. If only structural verification is possible, disclose it. Compare rendering after theme mapping so the original visual is not altered.
- Render every slide at presentation scale; compare to sources side by side and inspect a montage for role consistency; zoom into complex assets. Check every text box for clipping/overlap, every image for quality, and each page for visual grouping and reading order.
- Run the read-only structural audit, from the skill directory:
  `python3 scripts/audit_pptx.py output.pptx --contract contract.json --report audit.json`
  The contract format and intentionally limited checks are described in [references/design-contract.md](references/design-contract.md). Correct failures and review warnings; distinguish inherited/unknown formatting from confirmed defects. A structural pass is not a visual pass. Use a real PPT/WPS renderer when available and report actual verification boundaries.
- On a duplicate of one representative slide, select a paragraph, replace it with a sentence noticeably longer (about 20%), and verify natural wrap without old text ghosting. Test an independent image replacement and, if relevant, animation/media playback. Do not overwrite the delivery source during testing.
- When the user finds a systematic issue (fonts, spacing, sequence, duplicate elements, text fragments), audit all comparable slides and fix the root cause.

## 5. Deliver
Deliver a new version of PPTX, visual previews when requested, concise design contract and an audit note. Say what is genuinely editable, which assets stay raster/media, what was tested, and any unresolved limitations. Never market the workflow as perfect one-click image-to-PPT conversion.
