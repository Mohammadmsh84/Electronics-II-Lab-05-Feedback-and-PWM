from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
out = root / 'analysis'
out.mkdir(exist_ok=True)
plt.rcParams.update({'svg.fonttype': 'none', 'svg.hashsalt': 'lab',
                     'font.family': 'DejaVu Sans', 'axes.spines.right': False,
                     'axes.spines.top': False, 'axes.grid': True, 'grid.alpha': .22,
                     'axes.titleweight': 'bold', 'axes.labelcolor': '#23354d',
                     'text.color': '#172b43', 'font.size': 10.5})
blue, orange = '#185992', '#b74922'


def save(fig, name):
    fig.tight_layout(pad=1.5)
    fig.savefig(out / name, metadata={'Date': None})
    plt.close(fig)


def table(name, cols=None):
    return np.loadtxt(root / 'Results' / name, delimiter=',', skiprows=1, usecols=cols)


t, vin, vout, vcap = table('02b_PWM_waveform.csv').T
times = table('02b_PWM_summary.csv', (1, 3, 4, 5))
fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.1), sharey=True)
for ax, (start, ton, period, duty), name in zip(axes, times, ['Positive peak', 'Zero crossing', 'Negative peak']):
    use = (t > start - 8e-6) & (t < start + period + 9e-6)
    u = (t[use] - start) * 1e6
    ax.axvspan(0, ton * 1e6, color='#e0f2ef')
    ax.plot(u, vout[use], color=blue, label='Output')
    ax.plot(u, vcap[use], color=orange, label='Capacitor')
    ax.set(title=f'{name}   /   {duty:.2%}', xlabel='Time from rising edge (µs)', ylim=(-14, 15))
    assert abs(duty - ton / period) < 1e-6
axes[0].set_ylabel('Voltage (V)')
axes[1].legend(ncol=2, loc='lower center', bbox_to_anchor=(.5, -.43), frameon=False)
save(fig, 'pwm-periods.svg')

fig, axes = plt.subplots(1, 3, figsize=(13, 4.1))
for case, color in [('OFF', blue), ('ON', orange)]:
    label = 'Feedback ' + case.lower()
    f, zr, zi = table(f'03_FB_{case}_AC.csv', (0, 5, 6)).T
    axes[0].loglog(f, np.hypot(zr, zi), color=color, label=label)
    f, zr, zi = table(f'03_FB_{case}_Rout.csv').T
    axes[1].loglog(f, np.hypot(zr, zi), color=color, label=label)
    t, _, v = table(f'03_FB_{case}_transient.csv').T
    use = (t >= .028)
    axes[2].plot(1e3 * t[use][::8], v[use][::8], color=color, label=label)
for ax, side in zip(axes, ['Input', 'Output']):
    ax.set(xlabel='Frequency (Hz)', ylabel='Magnitude (Ω)', title=side + ' impedance')
axes[2].set(xlabel='Time (ms)', ylabel='Output (V)', title='Last two cycles')
axes[1].legend(ncol=2, loc='lower center', bbox_to_anchor=(.5, -.43), frameon=False)
save(fig, 'earlier-two-stage.svg')

# These LTspice captures use the revised collector resistors. Keep them separate
# from the earlier ngspice CSV files above.
fig, axes = plt.subplots(1, 2, figsize=(10.8, 3.8))
rows = ['case,window_start_s,window_end_s,input_pp_mV,output_pp_mV,output_mean_V']
for case, ax, color in zip(['OFF', 'ON'], axes, [blue, orange]):
    path = root / 'LTspice' / '03_TwoStage_Feedback' / f'03_FB_{case}_transient.raw'
    header, buf = path.read_bytes().split('Binary:\n'.encode('utf-16le'), 1)
    h = header.decode('utf-16le')
    names = [s.split()[1] for s in h.split('Variables:\n')[1].splitlines()]
    dtype = np.dtype([(names[0], '<f8')] + [(s, '<f4') for s in names[1:]])
    sig = np.frombuffer(buf, dtype=dtype)
    t = np.abs(sig['time']) + float(h.split('Offset:')[1].splitlines()[0])
    times = np.linspace(.028, .030, 2000, endpoint=False)
    assert t.min() <= times[0] and t.max() >= times[-1]
    vi, vo = [np.interp(times, t, sig[key]) for key in ('V(vin)', 'V(vout)')]
    rows.append(f'{case},0.028,0.030,{1e3*np.ptp(vi):.6f},{1e3*np.ptp(vo):.6f},{vo.mean():.6f}')
    ax.plot(times * 1e3, (vo - vo.mean()) * 1e3, color=color)
    ax.set(title=f'Feedback {case.lower()}   /   {np.ptp(vo)*1e3:.3f} mVpp', xlabel='Time (ms)',
           ylabel='Output relative to mean (mV)')
(out / 'revised-transients.csv').write_text('\n'.join(rows) + '\n', encoding='utf-8')
save(fig, 'revised-transients.svg')
