# blood-native-ui

A small, polished UI kit for [Blood Native](https://github.com/erkamyaman/blood-native): 21 components and a light/dark theme, built only from Blood Native's own views (`v.col`, `v.row`, `v.text`, `v.button`, `v.field`).

![Gallery in light and dark mode](docs/preview.png)

The preview is a mock drawn with the exact colors, sizes, paddings and radii from the source, not a phone screenshot.

## Components

Every component takes the caller's key and a `ui.Theme`. Get the theme for the phone's appearance with `ui.theme<Msg>(v)`, or pick one with `ui.light()` / `ui.dark()`.

| Component | What it draws |
| --- | --- |
| `ui.card` | Raised container with padding and a hairline border |
| `ui.section_header` | Small uppercase label above a group, optional trailing note |
| `ui.divider` | Hairline rule |
| `ui.inset_divider` | Hairline rule inset from the left, between grouped rows |
| `ui.inset_group` | iOS-style grouped container for rows |
| `ui.badge` | Tinted pill: neutral, accent, success, warning, danger |
| `ui.banner` | Inline message with a tone stripe, optional action or dismiss button |
| `ui.progress_bar` | Rounded track and fill, clamped to 0–100% |
| `ui.empty_state` | Glyph, title, message and optional button |
| `ui.button` | Primary, secondary, ghost, destructive; small, medium, large; disabled |
| `ui.segmented_control` | One choice out of a few |
| `ui.stepper` | Minus / value / plus, stops at min and max |
| `ui.chip` | Selectable pill for filters and tags |
| `ui.text_field` | Label, Blood Native text field, helper or error text |
| `ui.list_row` | Title, subtitle, trailing value / chevron / badge, optional tap |
| `ui.stat_card` | KPI label, value and delta badge |
| `ui.avatar` | Circle with up to two initials |
| `ui.glass_stage` | Rounded panel with a soft diagonal glow, the backdrop glass sits on |
| `ui.glass_card` | Translucent card with a specular hairline rim, top sheen and soft shadow |
| `ui.glass_pill` | Translucent pill button; selected gets the stronger glass and an accent rim |
| `ui.glass_bar` | Floating glass strip: title, optional detail, optional pill action |

## Use it in an app

Blood Native writes the app's `workspace.blood` itself and only lists `src`, `.blood-native/native` and `.blood-native/host`. A separate package outside `src` would be dropped from that list, so add the kit by copying its source files into your app:

```sh
mkdir -p src/ui
cp path/to/blood-native-ui/ui/*.blood src/ui/
rm src/ui/harness_tests.blood src/ui/package.blood
```

The files declare `namespace ui`, so the app calls them as `ui.card(...)`, `ui.button(...)` and so on. Nothing else changes in `src/package.blood`.

```blood
pub fn draw(s: State, mut v: native.View<Msg>) {
    let t = ui.theme<Msg>(v)
    v.scroll("page", native.Style { background: t.bg }) { v =>
        v.col("content", native.Style { padding: ui.S4, gap: ui.S3 }) { v =>
            ui.section_header<Msg>(mut v, "title", t, "Account", "")
            ui.card<Msg>(mut v, "profile", t) { v =>
                ui.stat_card<Msg>(mut v, "taps", t, "Taps", "${s.taps}", "+3 today", .Success)
                ui.button<Msg>(mut v, "save", t, "Save", .Save, .Primary, .Medium, false)
            }
        }
    }
}
```

### Signatures

```blood
ui.theme<Msg>(v: native.View<Msg>) -> ui.Theme
ui.card<Msg>(mut v, key, t, body: |mut native.View<Msg>| -> ())
ui.section_header<Msg>(mut v, key, t, title, trailing)          // trailing: "" for none
ui.divider<Msg>(mut v, key, t)
ui.inset_divider<Msg>(mut v, key, t, inset)
ui.inset_group<Msg>(mut v, key, t, body)
ui.badge<Msg>(mut v, key, t, label, tone)                       // tone: .Neutral .Accent .Success .Warning .Danger
ui.banner<Msg>(mut v, key, t, tone, title, message, end)        // end: .Nothing, .Action(label, msg), .Dismiss(msg)
ui.progress_bar<Msg>(mut v, key, t, value, tone)                // value: fraction, clamped
ui.empty_state<Msg>(mut v, key, t, glyph, title, message, action) // action: .Some((label, msg)) or .None
ui.button<Msg>(mut v, key, t, label, msg, kind, size, disabled) // kind: .Primary .Secondary .Ghost .Destructive; size: .Small .Medium .Large
ui.segmented_control<Msg>(mut v, key, t, labels, selected, send) // send: |u64| -> Msg
ui.stepper<Msg>(mut v, key, t, value, min, max, send)           // send: |i64| -> Msg
ui.chip<Msg>(mut v, key, t, label, selected, msg)
ui.text_field<Msg>(mut v, key, t, value, f: ui.FieldText, send) // send: |move str| -> Msg
ui.list_row<Msg>(mut v, key, t, title, subtitle, end, press)    // end: .Nothing .Value(str) .Chevron .ValueChevron(str) .Badge(str, tone); press: .Some(msg) or .None
ui.stat_card<Msg>(mut v, key, t, label, value, delta, tone)     // delta: "" for none
ui.avatar<Msg>(mut v, key, t, name, size, tone)
ui.glass_stage<Msg>(mut v, key, t, body)
ui.glass_card<Msg>(mut v, key, t, body)
ui.glass_pill<Msg>(mut v, key, t, label, selected, msg)
ui.glass_bar<Msg>(mut v, key, t, title, detail, action)          // detail: "" for none; action: .Some((label, msg)) or .None
```

`ui.FieldText` has `label`, `placeholder`, `helper` and `error` (all optional, default empty / false). When `error` is true the border and helper turn the danger color.

Every component is generic over your `Msg`. Blood needs `Msg: std.Storable` for components that capture values in a view closure, which every message type used with `native.Test` already is. `banner`, `stepper`, `empty_state`, `list_row` and `glass_bar` also need `Msg: std.Clone`, because they may send a message they only borrowed.

## Theme

| Token | Light | Dark |
| --- | --- | --- |
| `bg` | `#F6F5F3` | `#0E0E10` |
| `surface` | `#FFFFFF` | `#1A1A1D` |
| `sunken` | `#ECEBE8` | `#26262A` |
| `border` / `border_strong` | `#E4E2DE` / `#D3D0CB` | `#2C2C31` / `#3A3A40` |
| `text` | `#1C1B1A` | `#F2F1EF` |
| `text_secondary` | `#5F5C58` | `#B4B1AC` |
| `text_muted` | `#67635E` | `#9A9792` |
| `accent` / `accent_soft` | `#4338CA` / `#E8E7F9` | `#A5B4FC` / `#2B2C38` |
| `accent_solid` / `on_accent` | `#4338CA` / `#FFFFFF` | `#4F46E5` / `#FFFFFF` |
| `success` / `success_soft` | `#166534` / `#E3EDE7` | `#4ADE80` / `#203229` |
| `warning` / `warning_soft` | `#92400E` / `#F2E8E2` | `#FBBF24` / `#352E1E` |
| `danger` / `danger_soft` | `#B91C1C` / `#F7E4E4` | `#FCA5A5` / `#352B2D` |
| `danger_solid` / `on_danger` | `#B91C1C` / `#FFFFFF` | `#DC2626` / `#FFFFFF` |
| `neutral` / `neutral_soft` | `#44413D` / `#ECEBE8` | `#D6D3CF` / `#2A2A2F` |

Spacing is `ui.S1`…`ui.S8` (4, 8, 12, 16, 20, 24, 32). Radii are `ui.R_SM` 8, `ui.R_MD` 12, `ui.R_LG` 16, `ui.R_XL` 20 and `ui.R_PILL`. Type sizes are `ui.DISPLAY` 34, `ui.TITLE` 22, `ui.HEADLINE` 17, `ui.BODY` 16, `ui.CALLOUT` 15, `ui.FOOTNOTE` 13 and `ui.CAPTION` 12.

### Glass

Blood Native 0.2.1 has no backdrop-blur view. `native.Style` does support colors with alpha (`native.rgb(0xFFFFFF).fade(0.58)`), linear gradients (`gradient_to`, `gradient_angle`), borders and soft shadows (`shadow_y`, `shadow_blur`, `shadow_color`). The glass components use those: a translucent fill, a specular hairline rim, a 1 pt sheen along the top edge, and a soft shadow. Nothing here blurs what is behind it. A foreign `v.native` view could host a platform blur library such as `expo-blur`, but that library is not part of Blood Native or of this kit, so the kit does not depend on it.

Put glass on `ui.glass_stage`, or on other colored content, so the translucency is visible. On the plain page background it reads as a soft tinted surface.

| Token | Light | Dark |
| --- | --- | --- |
| `glass_bg` | white 58% | `#18181D` 58% |
| `glass_bg_strong` | white 80% | `#1E1E24` 76% |
| `glass_border` | white 90% | white 14% |
| `glass_highlight` | white 95% | white 26% |
| `glass_shadow` | `#2A2566` 14% | black 45% |
| `glass_glow_from` / `glass_glow_to` | `#CFCBFA` / `#F8D3E3` | `#34307A` / `#6B2F55` |

```blood
ui.glass_stage<Msg>(mut v, "stage", t) { v =>
    ui.glass_card<Msg>(mut v, "card", t) { v =>
        v.text("title", "Morning focus", native.Style { font_size: ui.HEADLINE, weight: .Semibold, color: t.text })
        ui.glass_pill<Msg>(mut v, "pin", t, "Pin", s.pinned, .Pin)
    }
    ui.glass_bar<Msg>(mut v, "bar", t, "Up next", "Design review · 14:00", .Some(("Pin", .Pin)))
}
```

All 55 text and fill pairs used by the components pass WCAG AA (4.5:1 for text). The results are in [docs/contrast.txt](docs/contrast.txt); rerun them with `python3 scripts/contrast.py < scripts/contrast-pairs.txt`. The same file lists 60 more pairs for `text`, `text_secondary` and `accent` on `glass_bg` and `glass_bg_strong`, composited over the plain page and over five points along the `glass_stage` glow. All 60 pass WCAG AA. Generate them with `python3 scripts/glass-contrast.py . | python3 scripts/contrast.py`.

## Gallery and tests

The library is checked with Blood 0.0.23, the version Blood Native 0.2.1 is tested with.

```sh
scripts/setup.sh ../blood-native   # copies blood-native's `native` package into ./native
blood check
blood lint ui
blood test
```

`blood test` runs the component tests in `ui/harness_tests.blood` and the gallery tests in `examples/gallery/src/main_tests.blood`, headless through `native.Test`.

To open the gallery on a phone or in a browser:

```sh
cd examples/gallery
npm install
npx expo start          # or: npm run web
```

The gallery needs the `ui` package as a workspace member, which `npx blood-native test` would overwrite, so run the gallery's Blood tests from the repository root with `blood test` instead.

## License

MIT
