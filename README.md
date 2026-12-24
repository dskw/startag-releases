# StarTag releases

A web page that installs the latest StarTag app on a tag over Bluetooth, with no app to install on the phone.

**Open it:** https://dskw.github.io/startag-releases/

It works in Chrome on Android and in Chrome or Edge on a computer. iPhone and iPad browsers have no Bluetooth access.

## Contents

| Path | Purpose |
|---|---|
| `index.html` | The whole page: catalog, Bluetooth transfer, status readout and instructions |
| `catalog.json` | Apps and their releases, newest first, with size and CRC-32 per slot image |
| `firmware/<app>/<version>/a.bin`, `b.bin` | One image per slot. The tag asks for the slot it is not running. |

## Releases

Each release is also listed under [Releases](https://github.com/dskw/startag-releases/releases) with both slot images attached. The page offers the newest release of each app. Older ones stay in the catalog so the status readout can name them.
