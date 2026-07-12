# FAILURE LESSONS · 2026-07-12T16:24:16-07:00

## Law
- Own anything we touch (Roku, Bluetooth, pages, mail, GPU).
- Basic crap makes fancy stuff work (perms, Permissive, chmod, auth, proof).
- Failures enter incidents/ · this bot codifies lessons · never invent.

## Patterns
- **own_what_we_touch**: 1 incident(s)
- **bluetooth**: 1 incident(s)
- **usb**: 1 incident(s)
- **split_brain**: 1 incident(s)
- **basics_pipe**: 1 incident(s)
- **basics_before_fancy**: 1 incident(s)
- **web_permissions**: 1 incident(s)
- **device_permission**: 1 incident(s)
- **loc_without_eyes**: 1 incident(s)
- **eat**: 1 incident(s)
- **catalog**: 1 incident(s)
- **CollX**: 1 incident(s)
- **teach**: 1 incident(s)
- **hovind**: 1 incident(s)
- **meter**: 1 incident(s)
- **ocr**: 1 incident(s)
- **cards**: 1 incident(s)
- **mix**: 1 incident(s)

## Open (own next)

- 20260710_bluetooth_usb_unowned.txt: Bluetooth / USB / plug-in devices ("fixing local machine" lane)
  - root: Touched the idea · never owned pairing/trust/agent control end-to-end
- 20260710_cursor_locked_voice_split.txt: Voice Jane vs Cursor Jane · quota lock
  - root: Two brains · no shared carry at first · fancy voice without pipe to hands
- 20260710_roku_ecp_403_lockout.txt: Roku ECP remote (Garage / Bedroom) via brin.hitme.dev/pages/roku + roku_ecp.py
  - root: Stick policy — Control by mobile apps ≠ Permissive. Software cannot flip it.

## Fixed (keep the basic)

- 20260710_pages_no_security_chmod.txt: brin.hitme.dev static deploy (UX redesign /pages/design)
- 20260712_eat_sutton_collx_spam.txt: eater_scan / eater_name stamped Don Sutton CollX raw>$2 on every tester chop
- 20260712_hovind_rule_spam.txt: hovind_context_grow appended 33k quote→rule rows with only 2 unique rules
- 20260712_identify_old_keep_mix.txt: OCR IDENTIFY_ALL mixed Jul11 keep/up_ junk (battery, heater dish, Dulac) into card ID

## Runnable checks (Brin)
- IF device control 403 → STOP spam · check permission/Permissive · log incident
- IF public page 403 after deploy → chmod a+rX before debugging fancy CSS
- IF we 'touch' BT/USB/Roku → require discover→trust→control→proof or OPEN incident
- IF fancy feature ships without basic auth/perms checklist → FAIL review

