"""Generate the nominal averaged voltage-loop analysis (SI units)."""
from pathlib import Path
import numpy as np
from scipy import signal,optimize
import matplotlib.pyplot as plt
from numpy.polynomial import Polynomial as P

folder = Path(__file__).resolve().parent
s = P([0, 1])
L, C, R, q = 80e-6, 40e-6, 6, 0.5
# Sense-node KCL: sense = (h*vo + j*vref)/B.
conductance = 1/3800 + 1/1000 + 1/10000
h, j = (1/3800)/conductance, (1/10000)/conductance
B = 1 + s*0.1e-6/conductance
K = 100 + 0.004*s
N = 24*(1-s*L/(R*q*q))/3.667
A = 1+s*L/(R*q*q)+s*s*L*C/(q*q)
num, den = N*K*h, A*s*B
char = den+num
refnum = N*((s+K)*B-K*j)
f = np.geomspace(.1, 1e5, 10000)
def loop(freq):
    z = 2j*np.pi*freq
    return num(z)/den(z)
gain = 20*np.log10(abs(loop(f)))
cross = [optimize.brentq(lambda x: abs(loop(x))-1, f[i], f[i+1])
         for i in np.where(np.diff(np.sign(gain)))[0]]
fc, = cross
pm = 180 + np.angle(loop(fc),deg=True)
sys = signal.TransferFunction(refnum.coef[::-1],char.coef[::-1])
t = np.unique(np.r_[np.linspace(0,.008,2001), np.linspace(.008,.08,1501)])
# Residues give the exact continuous-time step response at arbitrary times.
res,poles,_ = signal.residue(refnum.coef[::-1],(s*char).coef[::-1])
y = .01*np.real(np.exp(t[:,None]*poles)@res)
final = .01*refnum(0)/char(0)
z = 2j*np.pi*f
plant = 3.667*N(z)/A(z)
fig, ax = plt.subplots(2, 1, sharex=True, figsize=(6.5,3.7), layout='constrained')
ax[0].semilogx(f,20*np.log10(abs(plant)),color='black')
ax[1].semilogx(f,np.unwrap(np.angle(plant))*180/np.pi,color='black')
ax[0].set_ylabel('Plant gain (dB re 1 V/duty)')
ax[1].set_ylabel('Phase (deg)')
ax[1].set_xlabel('Frequency (Hz)')
for axis in ax:
    axis.grid(True,alpha=.25)
fig.savefig(folder/'plant-bode.pdf')
plt.close(fig)
# Inject an additive duty perturbation after the PWM modulator.
closed_duty = plant / (1 + loop(f))
fig, ax = plt.subplots(2, 1, sharex=True, figsize=(6.5,3.7), layout='constrained')
ax[0].semilogx(f,20*np.log10(abs(closed_duty)),color='black')
ax[1].semilogx(f,np.unwrap(np.angle(closed_duty))*180/np.pi,color='black')
ax[0].set_ylabel('Closed-loop gain (dB re 1 V/duty)')
ax[1].set_ylabel('Phase (deg)')
ax[1].set_xlabel('Frequency (Hz)')
for axis in ax:
    axis.grid(True,alpha=.25)
fig.savefig(folder/'closed-duty-bode.pdf')
plt.close(fig)
fig,ax=plt.subplots(2,1,sharex=True,figsize=(6.5,3.7),layout='constrained')
ax[0].semilogx(f,gain,color='black'); ax[0].axhline(0,color='.5',ls=':')
ax[1].semilogx(f,np.unwrap(np.angle(loop(f)))*180/np.pi,color='black')
for a in ax: a.grid(True,alpha=.25); a.axvline(fc,color='.45',ls='--')
ax[0].set_ylabel('Loop gain (dB)');ax[1].set_ylabel('Phase (deg)');ax[1].set_xlabel('Frequency (Hz)')
ax[0].plot(fc, 0, 'ko', ms=4)
ax[0].annotate(f'{fc:.1f} Hz, 0 dB', (fc, 0), xytext=(8, 9), textcoords='offset points')
phase_fc = pm - 180
ax[1].axhline(-180, color='.5', ls=':')
ax[1].plot(fc, phase_fc, 'ko', ms=4)
ax[1].annotate('', xy=(fc, phase_fc), xytext=(fc, -180),
               arrowprops=dict(arrowstyle='<->', color='black', shrinkA=0, shrinkB=0))
ax[1].annotate(f'PM = {pm:.0f}°', (fc, (phase_fc-180)/2),
               xytext=(8, -3), textcoords='offset points')
fig.savefig(folder/'feedback-bode.pdf');plt.close(fig)
fig,ax=plt.subplots(figsize=(6.5,2.4),layout='constrained')
ax.plot(1000*t,1000*y,color='black');ax.axhline(1000*final,color='.5',ls='--')
ax.set(xlabel='Time (ms)',ylabel='Output change (mV)');ax.grid(True,alpha=.25)
fig.savefig(folder/'feedback-step.pdf')
print(fc,pm,final,y.max(),t[y.argmax()],t[np.where(abs(y-final)>.02*final)[0][-1]+1])
print(refnum.coef/char(0),char.coef/char(0),char.roots())
