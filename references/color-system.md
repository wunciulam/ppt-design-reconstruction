# Extract and install the source palette

Color is a system, not a set of unrelated eyedropper guesses. The editor should surface the reconstructed palette in PowerPoint's native **Theme Colors**. Provide a palette reference alongside the PPTX.

## Extract and classify

1. Review representative original slide images for each archetype, then identify recurring flat backgrounds, headings, body, key data, sequence/labels, chart series and callouts. Reuse original theme or brand HEX values if supplied; only sample when actual values are unavailable.
2. Sample broad, flat interior regions on several slides. For small text sample the glyph interior at original resolution, excluding antialiasing fringes; exclude photos, incidental artwork, shadows and highlights. For gradients record actual stop candidates separately rather than averaging. Optionally run `python3 scripts/sample_palette.py image1.png image2.png` with Pillow to identify recurring candidate colors. Pixel coverage is not semantic importance: a large white canvas or full-photo background can dominate; a small accent can be a primary brand color.
3. Classify **primary brand, secondary, accent, background/surface, primary text, secondary text, muted text, semantic colors (if present), and chart/series colors**. Document usage and sampled pages/locations, mark sampled vs inferred. Preserve color relationships and contrast; do not impose blue or invent accent colors unnecessarily. If the original has fewer than six accent colors, use meaningful recurring shades/neutral shades from that palette or clearly labelled derived accessible variants rather than unrelated colors.
4. Map the palette to the 12 PowerPoint color-scheme slots. The first four are not an arbitrary set of accents: `dk1` primary dark text, `lt1` main light background, `dk2` secondary dark text/surface, `lt2` secondary light surface. `accent1` primary brand, `accent2` secondary brand, `accent3–6` real accent/semantic/chart roles (or documented variants), `hlink` and `folHlink` accessible link roles. Adapt for dark themes and verify contrast on actual backgrounds. Default color-map associations on masters/layouts should be checked.
5. Prefer native `a:schemeClr` references for editable objects that intentionally use a role (e.g. accent1 for primary brand), preserve original per-object RGB when exact visual sampling matters or theme mapping would degrade fidelity. Never globally replace all matching pixels; raster images, photos, charts and custom colors may be intentionally independent.

## Write theme colors to the PPTX

Use a new output path. Supply complete 12 slots and a name in JSON (see [the Folio example](../examples/folio/palette.json)):

```bash
python3 scripts/theme_palette.py input.pptx themed.pptx --palette examples/folio/palette.json
```

The script updates native color schemes in PPTX theme XML including their names; it preserves other ZIP members (slides, media, notes, relationships) and verifies all 12 slot colors. For decks with multiple intended themes, inspect the themes and select specific parts via `--theme ppt/theme/theme1.xml`; do not flatten their deliberate differences. Existing theme-referenced objects may change appearance, so compare every affected slide after the theme installation. Existing hard-coded object RGB colors remain unchanged. Native theme menus normally include derived tints/shades; they are created by the editor, not new invented sample roles.

## Acceptance

- Verify palette slots from the PPTX package independently of the visual preview.
- Open in PowerPoint or WPS; inspect the Theme Colors picker, add a new text box/shape, select primary and secondary theme colors, confirm the visual match, save/reopen a duplicate. If the actual editor is unavailable, report only structural verification; do not claim the theme picker has been tested.
- Confirm original visual contrast, native editable objects and original media remain intact. Supply semantic palette table and exact HEX values; distinguish original values from derived ones.
