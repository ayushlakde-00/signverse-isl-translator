# Frontend Tests

Frontend tests are **co-located** with the code they test
(`ComponentName.test.jsx` next to `ComponentName.jsx`), which is the
standard Vitest/Vite convention — Vitest discovers any `*.test.js(x)` file
across the whole `frontend/src/` tree automatically, no path configuration
needed.

This folder exists to satisfy the project's overall test-category structure
(`tests/unit`, `tests/integration`, `tests/api`, `tests/frontend`,
`tests/security`) documented in the root `README.md` — the actual test
files live at:

- `frontend/src/avatar/animationEngine.test.js` — keyframe interpolation, pose
  blending, and sequence playback (13 tests)
- `frontend/src/context/avatarStore.test.js` — zustand store logic: sequence
  playback, speed clamping, theme validation (8 tests)
- `frontend/src/services/apiClient.test.js` — token storage and error message
  extraction (7 tests)
- `frontend/src/components/ConfidenceBadge.test.jsx` — a React Testing
  Library component test (4 tests)

## Running

```bash
cd frontend
npm install
npm test          # runs `vitest run` — all 32 tests, one-shot
npx vitest         # watch mode
```

## Coverage

The animation engine suite here directly supersedes the ad-hoc
`verify_animation_engine.mjs` script written during Module 6 — same
assertions, formalized into a real `describe`/`it` suite so it runs in CI
and reports proper pass/fail per test rather than an all-or-nothing script.
