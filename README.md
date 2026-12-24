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
| `tools/publish.py` | Adds a release from a build's `ota-images.json` |

## Publishing a release

Build the app for both slots in the StarTag workspace, then:

```sh
python tools/publish.py --app idle-rpg --version 2027.01.05 --revision abc1234 \
    --manifest path/to/ota-images.json --notes "What changed"
git add -A && git commit -m "Idle RPG 2027.01.05" && git push
```

The page offers the first release of each app. Older releases stay in the catalog so the status readout can name them.
