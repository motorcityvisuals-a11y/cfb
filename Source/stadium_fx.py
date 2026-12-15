"""Build the 40-second stadium effects stems. For source audio see Foley.md."""
import argparse
from pathlib import Path
import subprocess
import wave

import numpy as np
from scipy import signal
from scipy.interpolate import PchipInterpolator

SR = 48000
LENGTH = 40
N = SR * LENGTH
OUT = Path(__file__).resolve().parents[1] / "GameDay" / "Audio"
T = np.arange(N) / SR


def read(source):
    data = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(source),
                                    "-t", "69", "-ac", "2", "-ar", str(SR),
                                    "-f", "f32le", "-"])
    return np.frombuffer(data, "<f4").reshape(-1, 2)


def filt(x, lo, hi):
    sos = signal.butter(2, [lo, hi], fs=SR, btype="bandpass", output="sos")
    return signal.sosfilt(sos, x, axis=0)


def rms(x):
    return np.sqrt(np.mean(x*x))


def envelope(t, points):
    return PchipInterpolator(*zip(*points))(t)


def controlled(x, t, seconds=1.6, depth=.65):
    """Ride long-term level without flattening short individual crowd reactions."""
    n = int(seconds * SR)
    pos = np.arange(0, len(t), n // 3)
    energy = [rms(x[max(0, i-n//2):i+n//2]) for i in pos]
    level = np.interp(t, t[pos], energy)
    return x / (level**depth * rms(x)**(1-depth))


def place(x, pan):
    return np.column_stack((x*np.sqrt(1-pan), x*np.sqrt(1+pan)))


def bowl(x, seed, reflections, tail):
    """Cross-feed from opposite stands, with scattered echoes in the open bowl."""
    rng = np.random.default_rng(seed)
    result = x.copy()
    for ch in range(2):
        t = np.arange(int(SR * 2.85)) / SR
        late = rng.normal(size=len(t)) * np.minimum(1, t/.21)**3 * np.exp(-t/.39)
        late = filt(late, 105, 3400)
        ir = tail * late / np.linalg.norm(late)
        for delay, level in [(.09,.50),(.163,.45),(.249,.56),(.362,.37),
                             (.444,.24),(.521,.27),(.639,.18),(.748,.13)]:
            ir[int((delay+rng.uniform(-.018,.018))*SR)] += reflections*level
        send = filt(.63*x[:,1-ch]+.37*x[:,ch], 55, 5200)
        result[:, ch] += signal.oaconvolve(send, ir, mode="full")[:len(x)]
    wet = result - x
    return x + np.hypot(reflections,tail) * wet * rms(x)/rms(wet)


def crowd(src):
    # Offset independent sections of the stands. Keep the natural attacks,
    # including the largest cheer just after the 28-second mark.
    rng = np.random.default_rng(734)
    voice = src.mean(axis=1)
    pos = np.arange(len(voice))
    x = np.zeros((N,2))
    for start, speed, pan, gain in [(10.45,1.0,-.16,.85),(1.1,.91,.77,.58),
                                    (24.2,1.057,-.79,.49),(36.2,.756,.38,.5),
                                    (15.3,.789,-.46,.56),(31.44,.883,.09,.4)]:
        y = np.interp((start + speed*T)*SR, pos, voice)
        y = filt(y, 88, 7700)
        y += .72*filt(y, 100, 430)
        x += place(gain*controlled(y,T), pan)
    # Section behind the camera responds to the crossing, then the far sideline answers.
    for start, offset, speed, duration, pan in [(2.1,.04,1.0,10,.60),(3,50.3,.89,15,-.59),
                                               (18,22,.96,19,.74),(24.7,.03,.93,15,-.45)]:
        i = round(start*SR)
        s = np.arange(duration*SR)/SR
        y = np.interp((offset + speed*s)*SR, pos, voice)
        y = controlled(filt(y, 135, 6900), s, depth=.28)
        window = envelope(s, [(0,0),(1, .6),(duration*.33,1),(duration*.72,.85),(duration,0)])
        x[i:i+len(s)] += place(y * window * .81, pan)
    # Clusters of nearby hand claps. Each spectator keeps a slightly different pace.
    for burst, count in [(4.35,18),(12.2,8),(20.4,8),(27.12,26),(32.42,17)]:
        for _ in range(count):
            freq = rng.uniform(800,1700)
            pan = rng.uniform(-.95,.95)
            when = burst+rng.uniform(0,2.2)
            dt = rng.uniform(.25,.43)
            level = rng.uniform(.012,.085)
            for _ in range(rng.integers(4,14)):
                i = int(when*SR)
                if i+4100 >= N:
                    break
                s = np.arange(4100)/SR
                clap = rng.normal(size=len(s))
                clap = filt(clap, freq, 7900) + .42*filt(clap, 500, freq)
                clap *= np.exp(-s/.013) + .68*np.exp(-((s-.007)/.0012)**2)
                x[i:i+len(s)] += place(level*clap/rms(clap),pan)
                when += dt+rng.normal(0,.023)
    reaction = envelope(T, [(0,-31),(2,-30),(3.7,-28),(4.5,-25),(5.6,-21),(7,-22),
                            (8.5,-25),(10,-31),(11.5,-30),(13,-27),(14.9,-25),
                            (17,-27),(20,-26),(22,-25),(24.5,-27),(26.5,-26),
                            (27.9,-24),(29,-21),(31,-20),(33,-22),(35,-21),
                            (36.7,-23),(38.7,-26),(40,-27)])
    x = bowl(x, 742, .29, .48)
    x /= rms(x)
    x *= (10**(reaction/20))[:,None]
    return x


def flyover(src):
    # Four staggered paths. The source already contains flyby motion, so introduce
    # a moderate additional pitch bend centred on each pass with smooth derivatives.
    rng = np.random.default_rng(807)
    t = T[:18*SR]
    x = np.zeros((len(t),2))
    pos = np.arange(len(src))
    for peak, anchor, rate, width, gain, ch in [
            (5.31,17.3,.96,.83,1,0), (5.45,38.7,.85,.68,.88,1),
            (5.53,18.1,1.09,.56,.76,1), (5.70,8.8,1.12,.73,.65,0)]:
        d = t-peak
        path = anchor+rate*d-.30*(np.sqrt(d*d+.47)-.686)
        y = np.interp(path*SR, pos, src[:,ch])
        y = filt(y, 33, 9500)
        y = controlled(y, t, seconds=2.2, depth=.52)
        # Turbulent high end and low pressure flutter are strongest overhead.
        air = filt(rng.normal(size=len(t)), 470, 8400)
        low = filt(rng.normal(size=len(t)), 39, 114)
        turbulence = filt(rng.normal(size=len(t)), .8, 11)
        wobble = np.clip(1+.15*turbulence/rms(turbulence),.55,1.55)
        y += wobble*(.23*air/rms(air)+.46*low/rms(low))*np.exp(-.45*np.abs(d))
        y *= gain*(1+(d/np.where(d<0,1.06,1.76))**2)**(-.84)
        x += place(y, -width*np.tanh(d/.98))
    x = bowl(x, 135, .24, .30)
    x = filt(x, 29, 11600)
    x *= envelope(t, [(0,.28),(2,.87),(4.5,1),(8,1),(12,.65),(16,.14),(18,0)])[:,None]
    stem = np.zeros((N,2))
    stem[:len(t)] = x * (.174/rms(x[5*SR:6*SR]))
    return stem


def write(name, x, peak_db):
    cap = 10**(peak_db/20)
    x *= envelope(T, [(0,0),(.12,1),(39.21,1),(40,0)])[:,None]
    x = cap*np.tanh(x/cap)
    pcm = np.rint(32767*x).astype("<i2")
    with wave.open(str(OUT / f"{name}.wav"),"wb") as dest:
        dest.setparams((2,2,SR,N,"NONE","not compressed"))
        dest.writeframes(pcm.tobytes())
    db = lambda a: np.round(20*np.log10(np.maximum(a,1e-8)),1)
    print(name, "peak",db(abs(x).max()),"rms",db(rms(x)), "dBFS")
    levels = db(np.mean(x.reshape(LENGTH,SR,2)**2,axis=1)**.5)
    print("L/R dBFS by second",levels[:(18 if name == "Flyover" else 40)].tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recordings", type=Path, help="Folder with college.mp3 and flyby.mp3")
    inputs = parser.parse_args().recordings
    OUT.mkdir(exist_ok=True, parents=True)
    write("Crowd", crowd(read(inputs / "college.mp3")), -6)
    write("Flyover", flyover(read(inputs / "flyby.mp3")), -3.5)
