# Generates Masar's sound effects and background music with ElevenLabs, then trims and levels them.
#   py make-sfx.py                 everything
#   py make-sfx.py right wrong     only these sounds
#   py make-sfx.py music           only the music loop
# Needs: pip install elevenlabs python-dotenv librosa soundfile, and ffmpeg on PATH.
# The API key comes from .env (ELEVENLABS_API_KEY), which is gitignored and never deployed.
import os, re, subprocess, sys, tempfile
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'audio', 'sfx')
from dotenv import load_dotenv
load_dotenv(os.path.join(HERE, '.env'))
from elevenlabs import ElevenLabs

SFX_MODEL = 'eleven_text_to_sound_v3'
# name: (prompt, seconds). Everything is dry and close so it sits clearly over the music.
SFX = {
    'pick':     ('Single bright oud string pluck, warm wooden resonance, short game select sound, dry, close-mic', 0.8),
    'alarm':    ('Short punchy two-hit alert: a sharp darbuka slap then a higher metallic slap, game warning, dry', 0.8),
    'flip':     ('Quick playing card flip, a stiff paper card swish and snap, close-mic, dry', 0.5),
    'tick':     ('Single crisp mechanical clock tick, close-mic, dry, no reverb', 0.5),
    'tock':     ('Single mechanical clock tock, slightly lower and woodier than a tick, close-mic, dry, no reverb', 0.5),
    'tick_hot': ('Single loud tense countdown tick with a deep heartbeat thump underneath, game show final seconds, dry', 0.5),
    'timeup':   ("Game show time's up buzzer, one loud short low buzz", 1.0),
    'right':    ('Correct answer sound for a quiz game: bright ascending sparkling bells with a quick qanun flourish, cheerful, short', 1.2),
    'wrong':    ('Wrong answer sound for a quiz game: two descending muted horn buzzes, playful not harsh, short', 1.0),
    'chip':     ('A heavy game piece placed on a wooden board: satisfying wooden clack with a soft deep darbuka doum', 0.6),
    'duel':     ('Fast darbuka drum roll building tension, ending on one big deep doum hit, Middle Eastern percussion', 1.4),
    'win':      ('Short triumphant victory fanfare, Arabic orchestra with oud, qanun and darbuka, celebratory, ending on a big hit', 3.5),
    'creep':    ('Creaking stretched spider web, an eerie low plucked string, short and mysterious', 0.9),
    'web':      ('Getting stuck in a sticky spider web: descending plucked oud notes then a wobbly elastic stretch, playful cartoon', 1.6),
}
MUSIC_PROMPT = ('Upbeat, playful instrumental Arabic background music for a family party board game. '
                'An oud plays a catchy melody in maqam Hijaz over a steady darbuka maqsum rhythm with riq '
                'tambourine and a soft bass, 98 bpm, warm and fun. Same energy the whole way through, no intro, '
                'no build-ups, no breaks, no ending, so it can loop. No vocals.')
MUSIC_MS = 75000

def ff(*args):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *args], check=True)

def peak_db(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'volumedetect', '-f', 'null', '-'],
                       capture_output=True, text=True)
    return float(re.search(r'max_volume: (-?[\d.]+) dB', r.stderr).group(1))

def finish_sfx(raw, dst):
    """Trim silence at both ends, fade the tail, peak-normalise to -1 dB, mono mp3."""
    tmp = dst + '.wav'
    trim = ('silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.005,'
            'areverse,silenceremove=start_periods=1:start_threshold=-55dB:start_silence=0.02,areverse')
    ff('-i', raw, '-af', trim, '-ac', '1', '-ar', '44100', tmp)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', tmp],
                               capture_output=True, text=True).stdout)
    gain = -1.0 - peak_db(tmp)
    fade = min(0.08, dur / 4)
    ff('-i', tmp, '-af', f'volume={gain:.2f}dB,afade=t=out:st={max(0, dur - fade):.3f}:d={fade:.3f}',
       '-c:a', 'libmp3lame', '-b:a', '128k', dst)
    os.remove(tmp)
    return dur

def make_loop(raw, dst):
    """Cut the track on downbeats so its length is a whole number of bars, then loudness-normalise."""
    import librosa, numpy as np, soundfile as sf
    y, sr = librosa.load(raw, sr=44100, mono=False)
    mono = librosa.to_mono(y)
    tempo, beats = librosa.beat.beat_track(y=mono, sr=sr, units='samples')
    beats = np.asarray(beats)
    bar = 8                                   # maqsum is felt in 8 beats per two bars at this tempo
    start = beats[np.searchsorted(beats, int(2.0 * sr))]                 # skip any opening swell
    usable = beats[beats >= start]
    n = ((len(usable) - 1) // bar) * bar
    end = usable[n] if n > 0 else len(mono)
    clip = y[..., start:end]
    x = int(0.03 * sr)                        # 30 ms crossfade of the tail into the head hides the seam
    head = clip[..., :x].copy()
    clip = clip[..., x:].copy()
    ramp = np.linspace(0, 1, x)
    clip[..., -x:] = clip[..., -x:] * (1 - ramp) + head * ramp
    wav = dst + '.wav'
    sf.write(wav, clip.T if clip.ndim > 1 else clip, sr)
    ff('-i', wav, '-af', 'loudnorm=I=-18:TP=-2:LRA=11', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '128k', dst)
    os.remove(wav)
    t = float(np.atleast_1d(tempo)[0])
    print(f'music: tempo {t:.1f} bpm, loop {(end - start - x) / sr:.2f}s from {start / sr:.2f}s')

def main():
    want = set(sys.argv[1:])
    os.makedirs(OUT, exist_ok=True)
    c = ElevenLabs()
    work = tempfile.mkdtemp()
    for name, (prompt, sec) in SFX.items():
        if want and name not in want: continue
        raw = os.path.join(work, name + '.mp3')
        with open(raw, 'wb') as f:
            for ch in c.text_to_sound_effects.convert(text=prompt, model_id=SFX_MODEL,
                                                       duration_seconds=sec, prompt_influence=0.7):
                f.write(ch)
        dur = finish_sfx(raw, os.path.join(OUT, name + '.mp3'))
        print(f'{name:9s} {dur:.2f}s')
    if not want or 'music' in want:
        raw = os.path.join(work, 'music.mp3')
        with open(raw, 'wb') as f:
            for ch in c.music.compose(prompt=MUSIC_PROMPT, music_length_ms=MUSIC_MS, model_id='music_v2_5',
                                      force_instrumental=True):
                f.write(ch)
        make_loop(raw, os.path.join(OUT, 'music.mp3'))

if __name__ == '__main__':
    main()
