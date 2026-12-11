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
