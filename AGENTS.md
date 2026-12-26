# AGENTS.md

`blood-native-ui` is a UI kit for Blood Native apps. Components live in `ui/*.blood` and declare `namespace ui`. They draw with Blood Native's `native.View<Msg>` only.

## Commands

```sh
scripts/setup.sh ../blood-native   # once: copies blood-native's native package into ./native (gitignored)
blood check
blood lint ui                     # lint only this kit; `blood lint` also reports blood-native's own files
blood test
python3 scripts/contrast.py < scripts/contrast-pairs.txt
python3 scripts/glass-contrast.py . | python3 scripts/contrast.py
python3 scripts/preview.py .      # redraws docs/preview.png
```

Use Blood 0.0.23, the version Blood Native 0.2.1 is tested with.

## Rules

- Only use views and styles that exist in blood-native's `blood/native`. Do not invent props.
- Components that capture values inside a `v.col` / `v.row` closure must declare `Msg: std.Storable`; without it Blood rejects the closure with `view_escapes`.
- Compute colors and flags before a closure and use the locals inside it.
- Every color comes from `ui.Theme`, never a literal, so light and dark both work. Keep every text pair at 4.5:1 or better.
- Add a headless test in `ui/harness_tests.blood` for each new component or state.
