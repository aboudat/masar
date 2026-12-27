# Generates Masar's spoken lines with ElevenLabs and keeps a take only when Whisper hears it right.
#   py make-voice.py            regenerate every clip
#   py make-voice.py lab win    regenerate only these clips
# Needs: pip install elevenlabs python-dotenv faster-whisper
# The API key comes from .env (ELEVENLABS_API_KEY), which is gitignored and never deployed.
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
from dotenv import load_dotenv
load_dotenv(os.path.join(HERE, '.env'))
from elevenlabs import ElevenLabs
from elevenlabs.types import VoiceSettings
from faster_whisper import WhisperModel

MODEL = 'eleven_v4'
SETTINGS = VoiceSettings(stability=0.5, similarity_boost=0.75)
TAKES = 4          # tries per line before giving up

# Each line: what the voice reads (Arabic carries tashkeel to pin the pronunciation) and what
# Whisper must hear back. "[excited]" is a delivery tag; it is not spoken.
LINES = {
    'ar': ('ms8dhofQeSN4lTrJ7YEQ', {        # the owner's own cloned voice (Masar Host - My Voice)
        'lab':    ('[excited] مُخْتَبَر!',            'مختبر'),
        'qafila': ('[excited] قافِلَة!',              'قافلة'),
        'manara': ('[excited] مَنارَة!',              'منارة'),
        'lughz':  ('[excited] لُغْز!',                'لغز'),
        'masrah': ('[excited] مَسْرَح!',              'مسرح'),
        'duel':   ('[excited] وَقْتُ التَّحَدّي!',    'وقت التحدي'),
        'web':    ('[excited] عِلِقْتُم في الشَّبَكَة!', 'علقتم في الشبكة'),
        'win':    ('[excited] مَبْروك! وَصَلْتُم!',    'مبروك وصلتم'),
    }),
    'en': ('ms8dhofQeSN4lTrJ7YEQ', {        # same cloned voice
        'lab':    ('[excited] Lab!',                          'lab'),
        'qafila': ('[excited] Caravan!',                      'caravan'),
        'manara': ('[excited] Minaret!',                      'minaret'),
        'lughz':  ('[excited] Riddle!',                       'riddle'),
        'masrah': ('[excited] Stage!',                        'stage'),
        'duel':   ('[excited] Challenge time!',               'challenge time'),
        'web':    ('[excited] Caught in the web!',            'caught in the web'),
        'win':    ('[excited] Congratulations! You made it!', 'congratulations you made it'),
    }),
}

# Arabic "web" is the owner's own recording passed through the voice changer with the cloned voice,
# because text-to-speech kept saying "علاقتم". A full run leaves it alone; name it to regenerate it.
KEEP = {('ar', 'web')}

def norm(s):
    s = re.sub(r'[\u064B-\u0652\u0640]', '', s.lower())          # tashkeel, tatweel
    s = s.replace('ة', 'ه').replace('ى', 'ي')
    s = re.sub('[أإآ]', 'ا', s)
    return ' '.join(re.sub(r'[^\w\s]', ' ', s).split())

def main():
    only = set(sys.argv[1:])
    tts = ElevenLabs()
    asr = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')
    failed = []
    for lang, (voice, lines) in LINES.items():
        os.makedirs(os.path.join(HERE, 'audio', lang), exist_ok=True)
        for name, (text, expect) in lines.items():
            if only and name not in only: continue
            if not only and (lang, name) in KEEP: continue
            path = os.path.join(HERE, 'audio', lang, name + '.mp3')
            tmp = path + '.take'
            for take in range(1, TAKES + 1):
                data = b''.join(tts.text_to_speech.convert(
                    text=text, voice_id=voice, model_id=MODEL, language_code=lang, voice_settings=SETTINGS))
                with open(tmp, 'wb') as f: f.write(data)
                segs, _ = asr.transcribe(tmp, language=lang, beam_size=5)
                heard = ' '.join(s.text.strip() for s in segs)
                ok = norm(heard) == norm(expect)
                print(f'{lang} {name:7s} take {take}: {"OK " if ok else "BAD"} heard "{heard}"')
                if ok:
                    os.replace(tmp, path); break
            else:
                os.remove(tmp); failed.append(lang + '/' + name)
    if failed:
        print('NOT REPLACED (no clean take):', ', '.join(failed)); sys.exit(1)
    print('all clips clean')

if __name__ == '__main__':
    main()
