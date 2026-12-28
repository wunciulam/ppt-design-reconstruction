# Design contract

Create the contract from the source and user instructions **before** reconstructing the full deck. One role has a deliberate, repeatable style; varying font size inside the same role is an exception, not a default.

Example (not a required theme):
| Role | Font size (pt) | Weight | Color |
| --- | --- | --- | --- |
| Page title | 28 | bold | 102547 |
| Section heading | 18 | bold | 102547 |
| Sequence | 20 | bold | 1649B9 |
| Body | 14 | normal | 394C65 |
| Caption | 12 | normal | 62748A |

For this example page titles share a fixed anchor; groups align to a common grid. The gap between a heading and its body is smaller than the gap between unrelated groups. Body line spacing is comfortable, e.g. 19pt for 14pt size, with no negative tracking. Record exceptions such as a cover or compact data table.

## Contract JSON

```json
{
  "allowed_fonts": ["Microsoft YaHei", "微软雅黑"],
  "size_step_pt": 2,
  "default_tracking": true,
  "roles": {
    "title": {"size_pt": 28, "bold": true, "color": "102547"},
    "body": {"size_pt": 14, "bold": false, "color": "394C65"}
  },
  "objects": [
    {"slide": 1, "id": 2, "role": "title", "expected_text": "示例标题"},
    {"slide": 1, "id": 3, "role": "body", "expected_text": "完整的一段话"}
  ]
}
```

Use real PowerPoint non-visual shape IDs (the inspector reports them). Slide is the actual presentation order, 1-based. Optional roles may omit fields, use e.g. `"allowed_sizes_pt": [16, 18]` for deliberate variants, or assign each variant its own role. Shape-level checks apply only to mapped objects. Unmapped text is reported for review. For mixed emphasis runs, omit bold/color expectations for that role and use visual review or map a more specific object. Expected text comparison normalizes whitespace, not words or punctuation. The audit is deliberately conservative: it checks explicit sizes, fonts, tracking, mapped roles and source text; missing style inheritance is a warning, not a claim that it is wrong. It can resolve straightforward color-scheme references via the slide layout/master/theme; complex inherited styles, theme overrides and transformed colors remain unresolved. It does not infer semantics, font rendering, actual text fit, meaningful overlap, graphic quality, animation playback, or whether image pixels contain duplicate text. Use render QA and edit tests for those.

## Delivery checklist
- [ ] Same source slide order and content; no invented facts.
- [ ] Each equivalent heading, sequence and body role consistent across comparable slides.
- [ ] Native paragraph frames, comfortable line spacing, no broken words or overlapping text.
- [ ] No embedded duplicate text in underlying artwork; text movement/replacement test.
- [ ] Complex visuals and original media intact, independent assets replaceable.
- [ ] Every slide rendered; selected source/target overlays and montage inspected.
- [ ] Real presentation editor test whenever achievable; limits disclosed.
