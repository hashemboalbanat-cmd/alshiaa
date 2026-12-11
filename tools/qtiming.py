"""Verse timings for the Quran player. MODE=explore prints what the APIs offer; MODE=build writes qt/<rid>/<n>.json"""
import json, os, sys, time, urllib.request
MODE = os.environ.get('MODE', 'explore')
def get(u, hdr=False):
    r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Origin': 'capacitor://localhost'}), timeout=60)
    b = r.read()
    return (json.loads(b), dict(r.headers)) if hdr else json.loads(b)
if MODE == 'explore':
    for u in ['https://api.qurancdn.com/api/qdc/audio/reciters?locale=ar', 'https://api.quran.com/api/v4/resources/chapter_reciters?language=ar']:
        try:
            j, h = get(u, True); print('URL', u, 'ACAO', h.get('Access-Control-Allow-Origin') or h.get('access-control-allow-origin'))
            L = j.get('reciters') or j.get('chapter_reciters') or []
            for x in L: print('  R', x.get('id'), '|', x.get('name') or x.get('reciter_name'), '|', (x.get('style') or {}) if isinstance(x.get('style'), str) else x.get('style'), '|', x.get('translated_name', {}).get('name') if isinstance(x.get('translated_name'), dict) else '')
        except Exception as e: print('FAIL', u, e)
    for u in ['https://api.qurancdn.com/api/qdc/audio/reciters/7/audio_files?chapter=1&segments=true', 'https://api.quran.com/api/v4/chapter_recitations/7/1?segments=true']:
        try:
            j, h = get(u, True); print('URL', u, 'ACAO', h.get('Access-Control-Allow-Origin') or h.get('access-control-allow-origin'))
            print(json.dumps(j, ensure_ascii=False)[:1500])
        except Exception as e: print('FAIL', u, e)
    try:
        j, h = get('https://mp3quran.net/api/v3/ayat_timing/reads', True); print('MP3Q reads ACAO', h.get('Access-Control-Allow-Origin'), json.dumps(j, ensure_ascii=False)[:2500])
    except Exception as e: print('FAIL mp3q', e)
    sys.exit(0)
# ---- build: one file per reciter, qt/<rid>.json = {"src": "mp3quran"|"qdc", "u": {surah: url} (qdc only), "t": {surah: [start ms of each ayah]}}
QREC = {'nufais': 'ahmad-nufais/r1', 'basit': 'abdulbasit-abdulsamad/r3', 'husary': 'mahmoud-husary/r1', 'afasy': 'mishary-alafasy/r1',
        'muaiqly': 'maher-muaiqly/r1', 'dosari': 'yasser-dosari/r1', 'minshawi': 'muhammad-minshawi/r1', 'sudais': 'abdulrahman-sudais/r1'}
QDC = {'basit': 2, 'husary': 6, 'afasy': 7, 'minshawi': 9, 'sudais': 3, 'dosari': 97}
reads = get('https://www.mp3quran.net/api/v3/ayat_timing/reads')
byf = {x['folder_url'].split('/audio/')[-1].strip('/'): x for x in reads}
os.makedirs('qt', exist_ok=True); report = {}
want = [x for x in (os.environ.get('IDS') or '').split(',') if x] or list(QREC)
for rid in want:
    f = QREC[rid]; out = None
    if f in byf and byf[f].get('soar_count', 0) >= 114:
        rd = byf[f]['id']; t = {}; ok = True
        for n in range(1, 115):
            for k in range(3):
                try: j = get(f'https://www.mp3quran.net/api/v3/ayat_timing?surah={n}&read={rd}'); break
                except Exception as e: time.sleep(2); j = None
            if not j: ok = False; break
            t[n] = [[int(a['ayah']), int(a['start_time'])] for a in j]
            if n == 1 or n == 112: print(rid, 'mp3q', n, json.dumps(j[:3])[:600])
            time.sleep(0.15)
        if ok: out = {'src': 'mp3quran', 'read': rd, 't': t}
    if out is None and rid in QDC:
        t, u = {}, {}
        for n in range(1, 115):
            j = get(f'https://api.qurancdn.com/api/qdc/audio/reciters/{QDC[rid]}/audio_files?chapter={n}&segments=false')['audio_files'][0]
            u[n] = j['audio_url']; t[n] = [[int(v['verse_key'].split(':')[1]), int(v['timestamp_from'])] for v in j['verse_timings']]
            time.sleep(0.15)
        out = {'src': 'qdc', 'u': u, 't': t}
    if out:
        json.dump(out, open(f'qt/{rid}.json', 'w'), separators=(',', ':')); report[rid] = (out['src'], sum(len(v) for v in out['t'].values()))
    else: report[rid] = None
print('REPORT', json.dumps(report))
