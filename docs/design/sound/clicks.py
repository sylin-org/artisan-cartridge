"""A listening sketch for the two fascia catches. No hardware samples."""
from pathlib import Path
import wave
import numpy as np

RATE = 48000
LEFT, RIGHT = .535, 1.012


def render():
    rng = np.random.default_rng(5070)
    dry = np.zeros((int(RATE*1.65), 2))

    def place(start, signal, pan):
        for ch, side in enumerate((-1, 1)):
            i = round(RATE*(start + max(0, -side*pan)*.00041))
            dry[i:i+len(signal),ch] += signal*np.sqrt((1+side*pan)/2)

    def grain(t, width):
        noise = rng.normal(size=len(t))
        soft = np.convolve(noise, np.hanning(width), mode="same")
        return np.diff(soft, prepend=0)/np.std(np.diff(soft))

    # A short, quiet stroke over the lead-in. Uneven pressure as it seats.
    def slide(end, length, pan, level):
        t = np.arange(round(RATE*length))/RATE
        u = t/length
        pressure = np.interp(u, np.linspace(0,1,9), [0,.3,.44,.26,.5,.4,.72,1,0])
        ribs = 1 + .24*np.sin(2*np.pi*(27*t+115*t*t))
        place(end-length,level*pressure*ribs*(grain(t,89)+.46*grain(t,25)),pan)

    def strike(at, pan, level, pitch, body):
        t = np.arange(round(.21*RATE))/RATE
        # Short contact impulse, several lossy plastic modes and the wider face.
        s = .72*grain(t,11)*np.exp(-t/.00145)
        s += .34*grain(t,38)*np.exp(-t/.0043)
        for f, tau, gain in [(5350,.0014,.22),(3675,.0024,.45),(2280,.003,.58),
                             (1550,.0041,.42),(925,.0057,.47),(608,.007,.39),
                             (382,.010,.40*body),(216,.014,.37*body),(141,.017,.21*body)]:
            freq = f*pitch*rng.uniform(.965,1.035)
            s += gain*np.sin(2*np.pi*freq*t+rng.uniform(0,2*np.pi))*np.exp(-t/tau)
        place(at,level*s*(1-np.exp(-t/.00007)),pan)

    slide(.32,.22,0,.024)
    strike(.310,0,.15,.76,1.15)
    for at, pan, level, pitch, body in [(LEFT,-.50,.94,1.05,.82),(RIGHT,.50,1,.96,1.32)]:
        slide(at-.012,.147,pan,.041)
        strike(at-.026,pan,.13,.79,.61)
        strike(at-.0058,pan,.29,1.25,.43)
        strike(at,pan,level,pitch,body)
        strike(at+.0084,pan*.75,.37,pitch*.81,body)
        strike(at+.019,pan*.66,.12,pitch*.91,.77)

    # A close listening position over a tabletop, with a few early reflections.
    mix = dry.copy()
    for lag, gain in [(.0023,.17),(.0052,.11),(.0117,.08),(.024,.045),(.038,.024)]:
        i = round(RATE*lag)
        mix[i:] += gain*dry[:-i,::-1]
    for ch in range(2):
        tail = rng.normal(size=9600)*np.exp(-np.arange(9600)/(RATE*.039))
        n = 1 << (len(dry)+len(tail)).bit_length()
        wet = np.fft.irfft(np.fft.rfft(dry.mean(axis=1),n)*np.fft.rfft(tail,n),n)
        mix[850:,ch] += .006*wet[:len(dry)-850]
    mix = np.tanh(.88*mix)
    mix *= .81/np.abs(mix).max()
    return np.rint(mix*32767).astype("<i2")


if __name__=="__main__":
    with wave.open(str(Path(__file__).with_name("Fascia.wav")), "wb") as out:
        out.setparams((2,2,RATE,0,"NONE","NONE"))
        out.writeframes(render().tobytes())
