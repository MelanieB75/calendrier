"""Lit les fils RSS officiels de franceinfo et du Monde et garde les titres les plus récents dans actus.json."""
import json, sys, time, html, re, os
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

FILS = {
    'franceinfo': (['https://www.franceinfo.fr/titres.rss', 'https://www.francetvinfo.fr/titres.rss'], ('franceinfo.fr', 'francetvinfo.fr')),
    'lemonde': (['https://www.lemonde.fr/rss/en_continu.xml', 'https://www.lemonde.fr/rss/une.xml'], ('lemonde.fr',)),
}

def lire(url, sites):
    q = urllib.request.Request(url, headers={'User-Agent': 'calendrier-familial/1.0 (lecteur RSS personnel; +https://github.com/MelanieB75/calendrier)', 'Accept': 'application/rss+xml, application/xml'})
    with urllib.request.urlopen(q, timeout=25) as r:
        racine = ET.fromstring(r.read(3_000_000))
    vus, l = set(), []
    for i in racine.iter('item'):
        t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', i.findtext('title') or ''))).strip()
        u = (i.findtext('link') or '').strip()
        p = urlparse(u)
        if not t or u in vus or p.scheme != 'https' or not any(p.netloc == s or p.netloc.endswith('.' + s) for s in sites):
            continue
        try:
            d = int(parsedate_to_datetime(i.findtext('pubDate')).timestamp() * 1000)
        except Exception:
            d = 0
        vus.add(u)
        l.append({'t': t[:240], 'u': u, 'd': d})
    l.sort(key=lambda a: -a['d'])
    return l[:6]

def main(sortie, ancien):
    try:
        res = json.load(open(ancien, encoding='utf-8'))
    except Exception:
        res = {}
    ok = 0
    for k, (urls, sites) in FILS.items():
        for u in urls:
            try:
                l = lire(u, sites)
                if not l:
                    raise ValueError('aucun titre')
            except Exception as e:
                print(k, urlparse(u).netloc + urlparse(u).path, 'échec :', type(e).__name__, str(e)[:120])
                continue
            res[k] = {'m': int(time.time() * 1000), 'l': l}
            ok += 1
            print(k, urlparse(u).path, len(l), 'titres, le plus récent a', round((time.time() - l[0]['d'] / 1000) / 60), 'min')
            break
    json.dump(res, open(sortie, 'w', encoding='utf-8'), ensure_ascii=False)
    return 0 if ok == len(FILS) else 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
