# Open Seed

[Browse Open Seed](https://coolcode.ca/openseed/) to find the Canadian source files behind CoolCode, official Linux torrents, openly licensed archive films and downloadable research data with source provenance and dated availability checks.

<!-- coolcode:guide -->
Listen to Anne of Green Gables or zoom in on a Chatham postcard in the Canadian torrent guide. Open the archive record for a single chapter or image. Compare transfer times on fibre and dial-up, explore Linux installers in Distro Pilot or open the grocery table behind Price Atlas. Torrent checks cover metadata. Actual transfer time depends on your connection and available peers.
<!-- /coolcode:guide -->

[Browse Canadian audiobook and postcard torrents](https://coolcode.ca/openseed/canadian-torrents/)

Use **Download type** to limit results to direct files or torrents. It works with the publisher, collection and size filters, and the CSV export uses the filtered results.

## Sources and interpretation

- Canadian data pairs each publisher download with the corresponding CoolCode explorer. Statistics Canada supplies whole tables under the [Statistics Canada Open Licence](https://www.statcan.gc.ca/en/terms-conditions/open-licence). Municipal records come from the City of Calgary and Edmonton Arts Council via City of Edmonton Open Data. See the terms on each card. Artwork rights remain separate. A tool can filter or transform the table and may use another edition.
- Official Ubuntu LTS release folders and desktop flavours, Debian current amd64/arm64 net installers, amd64 DVD and live desktop torrent directories and the Arch download page. The collector discovers current torrent filenames from these pages; it does not guess versioned download paths. Linux distributions contain individually licensed packages and some installers include separately licensed firmware.
- Internet Archive metadata for configured films. Only explicit public-domain, CC BY or CC BY-SA licence URLs are admitted. The uploader supplies the licence; Open Seed is not a rights clearance service. Torrent payload totals may include multiple encodings and metadata files.
- Zenodo public research records found by configured searches, filtered to open-access datasets with allowlisted licences. Queries contribute in rotation up to the shared limit. The card selects the smallest file from each record for a lightweight entry point, displays its filename/size/checksum, and separately shows the full record's size and file count. The source page provides all files and citations.

This is not a full catalogue or a recommendation to execute software. There are no embedded torrent clients, seeding, magnet auto-launches, invented live seeder counts or unlicensed-media searches. Academic Torrents was investigated but its feed was unavailable from the collection environment; it is not represented as verified data.

## Distro Pilot links

Each Linux card and the [Linux guide](https://coolcode.ca/openseed/linux-torrents/) link to the [installer comparison](https://coolcode.ca/distropilot/records/install-images/) with the exact public Open Seed item ID. Interactive cards also pass the selected speed. The comparison reads the two CoolCode catalogues, matches release series where possible and links back to the individual download. Package records describe the release repository, which can differ from the contents of an image. The two tools refresh independently.

To add another family, collect its Linux metadata as documented below. In Distro Pilot add the filename rule to `web/images-model.mjs` and test the corresponding repository ID and support scope. Keep speed presets aligned there and in `web/index.html`. New Linux listings get comparison links automatically, including unmatched images with size evidence only. The existing build and deployment steps publish the links with the guide.

## Verification and scheduling

**Browser tool · Check and publish** runs daily at **10:17 UTC** and on manual dispatch. A bounded GET parses each small torrent (maximum 4 MB). A research-file check sends `Range: bytes=0-0`, reads at most one byte and closes the response even if the server ignores Range. Canadian table checks read at most 64 bytes, reject HTML and check ZIP prefixes. File sizes come from full response lengths or the totals in range headers. Unknown sizes sort last and are omitted when a size cap applies. Full media, installer and dataset payloads are not downloaded. HTTP failures are shown beside the affected item. A publisher can refuse an automated request even when the file works in a browser. Source-published checksums are shown where available, with algorithm and filename; no claim is made that the payload itself was verified.

All requests are HTTPS to explicit source-domain families. Redirects are checked against the same allowlist. A source metadata failure preserves the prior complete catalogue and fails the refresh; it cannot publish an empty successful edition. Successful source collection can report unavailable individual downloads. `web/data/catalogue.json` contains `checked_at`, individual check dates, source counts and availability states. Source data is committed only after unit, build and browser checks succeed, before Pages deployment. Publication workflows are serialized and scheduled/manual runs check out current `main`.

The collector retries a Zenodo or Internet Archive JSON request once after two seconds for a timeout, interrupted connection or HTTP 500, 502, 503 or 504. It honours explicit waiting instructions by ending the refresh. Rate limits, access refusals, invalid metadata and file availability checks receive no retry.

The independent watchdog should probe `/openseed/data/catalogue.json`, field **`checked_at`**, with a 72-hour freshness threshold and dispatch `.github/workflows/pages.yml`. The generated weekly `schedule-guard.yml` allowlists that collector and itself; it is not a replacement for freshness monitoring. No API keys are needed.

## Expand or customize

Edit `config/sources.json`.

- Add Canadian files under `canada` with a unique ID, publisher, download and terms URLs, a short description and a related CoolCode view. Verify that the view uses the table. Allowlist any new download host in `scripts/refresh.py`. Calgary and Edmonton public art use their version 3 CSV exports. Keep each export ID aligned with its publisher page. The bounded check rejects JSON error responses even if a server reports HTTP 200.

- Add official distribution index entries using the existing listing adapter. Include a documented licence/redistribution link and checksum filename. Add a separate adapter for a substantially different publisher format; do not silently scrape arbitrary hosts.
- For a Canadian pick, review the item and torrent contents, then add the exact title and a short note under `archive.culture`. A missing torrent, changed title or missing Public Domain Mark stops publication for review. The mark describes the source’s assessment. Check local rights before sharing.
- Add another Internet Archive identifier under `archive.ids`. It appears only if its metadata contains an allowlisted open licence and an actual torrent file.
- Change `zenodo.queries`, its search row count and the allowed licence IDs. Dataset filters still apply. `max_items_per_source` limits each Linux listing and the combined Zenodo selection to 1–50 entries. Explicit archive and Canadian lists are separate.

Run `python3 scripts/refresh.py`, review `web/data/catalogue.json`, run the checks, and push to `main`; alternatively push configuration and manually dispatch **Browser tool · Check and publish**. Adding sources must also update the explicit HTTPS host allowlist where needed, tests and this source note. Ordinary code pushes build offline from the saved catalogue and do not imply a fresh download check.

```sh
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
```

CI tests the real saved catalogue, combined filters, safe text rendering, project subpaths and mobile layout with Chromium. `dist/` is generated and not committed. The homepage catalogue and watchdog are maintained centrally in `jsdyer/jsdyer.github.io`.

The offline builder writes five searchable collection guides and a project sitemap. Record links use public IDs and an optional speed preset in URL fragments. A removed release displays a missing-record message. The main list adds twelve cards at a time and CSV covers every match. Ideal transfer time divides eight times the listed byte count by decimal bits per second. Dial-up is included for the curious.

## Privacy

Filtering happens in browser memory and is not saved. Original-source, download and external-search links contact their respective providers only when opened. The external-search links include the search terms. CoolCode's standard aggregate page counter receives the tool ID, not filters. CSV export is local and protects leading spreadsheet formula characters.

## Source documentation

- [Ubuntu official torrents](https://ubuntu.com/download/alternative-downloads) and [verification](https://ubuntu.com/tutorials/how-to-verify-ubuntu)
- [Debian official torrents](https://www.debian.org/CD/torrent-cd/)
- [Arch download and verification](https://archlinux.org/download/)
- [Internet Archive metadata API](https://archive.org/developers/md-read.html)
- [Zenodo developers](https://developers.zenodo.org/) and [licence/data policies](https://about.zenodo.org/policies/)
