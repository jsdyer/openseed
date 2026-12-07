"""Build independently readable collection guides from the saved edition."""
from html import escape
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree as ET

GUIDES = [
    ("canadian-torrents", "Canadian culture", "Free Canadian audiobook and postcard torrents",
     "Listen to Canadian novels on LibriVox or look for familiar buildings in historic Ontario postcards from the University of Windsor collection. For one chapter or image, open the archive record and choose a single file. A torrent can include several formats. Other peers can see your IP address and your client may upload. These records carry the Internet Archive contributor’s Public Domain Mark. Check local rights for each file before sharing. A working torrent link cannot establish safety or the presence of peers.",
     "Review the file list with Torrent Lens", "torrentlens"),
    ("canadian-data", "Canadian data", "Download the Canadian data behind CoolCode",
     "Start with monthly grocery prices, national baby names or municipal art. Each entry pairs a publisher file with a tool for exploring it. Statistics Canada ZIP files contain full tables and metadata. The tool may use a subset or an earlier edition.",
     "Find more federal datasets", "datasetexplorer"),
    ("linux-torrents", "Linux", "Official Linux installer torrents by distribution",
     "For a small Debian installer, try netinst. To try different desktops before installing, browse Debian live images. Check your CPU architecture and the release number on the publisher’s page. Compare the completed image with the publisher’s signed checksums.",
     "Compare installer sizes, packages and support in Distro Pilot", "distropilot/records/install-images"),
    ("archive-films", "Archive media", "Download archive films and open animation",
     "Try an early street scene or a short animated film. Open the Internet Archive record to stream a single version where available. A torrent may include several encodings. Check uploader licence claims and any separate music or footage rights before reuse.",
     "Inspect the files in a torrent with Torrent Lens", "torrentlens"),
    ("research-data", "Research data", "Browse open research datasets on Zenodo",
     "Start with a subject and open its Zenodo record for the authors, citation and full file list. Open Seed checks the smallest file, which can be a short readme. The record can be much larger. Check the licence on the specific edition.",
     "Explore exoplanet measurements in Planet Papers", "planetpapers"),
]


def anchor(label, url):
    if urlsplit(url).scheme != 'https':
        raise ValueError("Expected HTTPS source")
    return f'<a href="{escape(url, quote=True)}" rel="noreferrer">{escape(label)}</a>'


def guides(stage, data, tool, counter):
    base = 'https://coolcode.ca' + tool['url']
    sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = base
    links = []
    for path, kind, title, intro, related, slug in GUIDES:
        items = [i for i in data['items'] if i['kind'] == kind]
        if not items:
            raise ValueError('Empty collection ' + kind)
        dest = stage / path
        dest.mkdir()
        url = base + path + '/'
        ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = url
        links.append(f'<a href="./{path}/">{escape(title)}</a>')
        cards = []
        for item in items:
            actions = anchor('Publisher record', item['source_url']) + ' · ' + anchor(item['license_label'], item['license_url'])
            if item.get('related_url'):
                actions += '<p>' + anchor(item['related_label'], item['related_url']) + '</p>'
            if kind == 'Linux':
                comparison = 'https://coolcode.ca/distropilot/records/install-images/?a=' + quote(item['id'], safe='')
                actions += '<p>' + anchor('Compare this image in Distro Pilot', comparison) + '</p>'
            action = '../#item=' + quote(item['id'], safe='')
            size = f"{item['size_bytes']:,} bytes" if item.get('size_bytes') is not None else 'Size unknown'
            state = {'available':'Link responded','unavailable':'Link unavailable','unverified':'Check inconclusive'}[item['availability']]
            cards.append(f'''<article class="card"><div class="kind">{escape(item['provider'])}</div>
<h2>{escape(item['title'])}</h2><p>{escape(item['description'])}</p>
<p>{size} · {state} · {escape(item['checked_at'][:10])} UTC</p><div>{actions}</div><a class="source" href="{action}">View download and checks</a></article>''')
        page = f'''<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Open Seed</title><meta name="description" content="{escape(intro.split('. ')[0])}. Browse {len(items)} entries with publisher links, rights labels and dated checks.">
<link rel="canonical" href="{url}"><link rel="stylesheet" href="../style.css">{counter}</head>
<body data-tool-id="{tool['id']}"><header><a href="https://coolcode.ca/">CoolCode.ca</a><a href="../">Open Seed</a></header>
<main class="guide"><h1>{escape(title)}</h1><p>{escape(intro)}</p>
<p>{len(items)} entries with individual check dates. Checks cover the torrent metadata or a small file sample. Availability can change.</p>
<p><a href="../#kind={quote(kind)}">Filter this collection and estimate download times</a> · {anchor(related, 'https://coolcode.ca/'+slug+'/')}</p>
<section class="results">{''.join(cards)}</section></main></body></html>'''
        (dest / 'index.html').write_text(page, encoding='utf8')
    ET.ElementTree(sitemap).write(stage / 'sitemap.xml', encoding='utf8', xml_declaration=True)
    return ' · '.join(links)
