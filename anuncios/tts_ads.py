# Locucion de los anuncios de Meta de Nazar AI (Finanzas Personales 2027).
# Usa la misma clave de Google TTS que render_social.py; si falla, usa edge-tts (gratis).
import json, os, re, base64, subprocess, sys
import requests

BASE = os.path.dirname(os.path.abspath(__file__))
jobs = json.load(open(os.path.join(BASE, 'tts_jobs.json'), encoding='utf-8'))
src = open(os.path.join(BASE, '..', 'render_social.py'), encoding='utf-8').read()
key = re.search(r'GOOGLE_TTS_KEY\s*=\s*"([^"]+)"', src).group(1)
out = os.path.join(BASE, 'tts'); os.makedirs(out, exist_ok=True)
log = []
for j in jobs:
    path = os.path.join(out, j['id'] + '.mp3')
    try:
        r = requests.post('https://texttospeech.googleapis.com/v1/text:synthesize?key=' + key, json={
            'input': {'text': j['text']},
            'voice': {'languageCode': j.get('lang', 'es-US'), 'name': j['voice']},
            'audioConfig': {'audioEncoding': 'MP3', 'speakingRate': j.get('rate', 1.0), 'pitch': j.get('pitch', 0), 'sampleRateHertz': 44100}
        }, timeout=60)
        r.raise_for_status()
        open(path, 'wb').write(base64.b64decode(r.json()['audioContent']))
        log.append(j['id'] + ' google ' + j['voice'])
    except Exception as e:
        print('google fallo', j['id'], e, file=sys.stderr)
        rate = '+%d%%' % round((j.get('rate', 1.0) - 1) * 100)
        subprocess.run(['edge-tts', '--voice', j.get('edge', 'es-PE-AlexNeural'), '--rate', rate, '--text', j['text'], '--write-media', path], check=True)
        log.append(j['id'] + ' edge ' + j.get('edge', 'es-PE-AlexNeural'))
open(os.path.join(out, 'log.txt'), 'w').write('\n'.join(log) + '\n')
print('\n'.join(log))
