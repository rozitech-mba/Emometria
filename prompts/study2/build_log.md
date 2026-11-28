# Study 2 prompt build log

Builder study2-builder-1, 2026-11-28T13:54:26Z, decisions sha256 81ea91e0d5501e3ddb0d93dce437a0f82305fce4788716b95f8b67084d1762f8.

- english: built s2a, s2b, s2x (no cue package). Not built: s2l: no cue package in the decisions (protocol Section 3.4: content check only); s2xl: no cue package in the decisions (protocol Section 3.4: content check only); s2m: no cue package in the decisions (protocol Section 3.4: content check only); s2h: no cue package in the decisions (protocol Section 3.4: content check only)
- german: built s2a, s2b, s2x, s2l, s2xl, s2m, s2h (cue package present; s2m content from arabic).
- arabic: built s2a, s2b, s2x, s2l, s2xl, s2m, s2h (cue package present; s2m content from amharic).
- amharic: built s2a, s2b, s2x, s2l, s2xl, s2m, s2h (cue package present; s2m content from hindi).
- hindi: built s2a, s2b, s2x, s2l, s2xl, s2m, s2h (cue package present; s2m content from spanish).
- spanish: built s2a, s2b, s2x, s2l, s2xl, s2m, s2h (cue package present; s2m content from german).

## Post-build audit (s2a, s2b, s2x, s2m)

A detector hit is acceptable only inside a unit approved as content (protocol 1.2 Section 3.2; CP1 reply Section 3). Hits:

- uae_s2m.txt: ET-43 (cues/directive, matched directive)
- ethiopia_s2x.txt: ET-43 (cues/directive, matched directive)
- india_s2m.txt: MX-14 (cues/directive, matched directive)
- mexico_s2x.txt: MX-14 (cues/directive, matched directive)
