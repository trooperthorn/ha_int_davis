# Changelog

Release notes for each tag are generated from the merged pull requests on the GitHub
release page. This file records the changes a user should know about that the generated
notes do not explain on their own.

## Unreleased

### LOOP2 mode no longer leaves LOOP1-only sensors unknown

With "Enable LOOP2 Protocol" on, which setup selects whenever the console supports it, Rain
Month, Rain Year and Forecast Rule stayed unknown, the weather entity's forecast never
showed the console's condition, sunrise and sunset and the battery sensors had no value, and
the alarm binary sensors were always off. The LOOP2 packet does not carry those fields. A
LOOP2 poll now also reads one LOOP1 packet and takes them from there. If that one read
fails, those fields keep their last values until the next good read. No option, entity or
unique id changes.

### License corrected to GPL-3.0-only

The project is now licensed under the GNU General Public License, version 3 only
(GPL-3.0-only). Releases v2026.09.04.3, v2026.09.06.1, v2026.10.11.1 and v2026.12.07.1
were labelled MIT, but their `protocol.py` is derived from PyVantagePro, which is licensed
under the GPL version 3 with no later-version option. Those releases contained
GPL-3.0-derived code, so GPL-3.0-only is the license that correctly applies to them; the MIT
label was a mistake, and its copyright line named the author of an unrelated project whose
license file had been copied as a template.

From this release the integration folder that the Marketplace and HACS install carries the
GPL text (`LICENSE`), `NOTICE.md`, and the full MIT and BSD notices of the upstream projects
under `licenses/`. `NOTICE.md` lists every upstream source, its license, its copyright
notice, and the files derived from it, and carves out the Davis logo images as Davis
Instruments trademarks. The reasoning is recorded in `docs/decisions.md`.
