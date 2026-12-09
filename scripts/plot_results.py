"""Plot the archived supplementary results after running reproduce_tables.py.

Requires Matplotlib. This script does not train or evaluate models.
"""

from pathlib import Path
import csv

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'figures'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10,
    'axes.titlesize': 11, 'axes.titleweight': 'bold',
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.edgecolor': '#75818b', 'axes.labelcolor': '#263442',
    'xtick.color': '#354451', 'ytick.color': '#354451',
    'grid.color': '#e3e7ec', 'grid.linewidth': .7,
    'pdf.fonttype': 42, 'ps.fonttype': 42,
})
BLUE, GREEN, ORANGE = '#2b6cb0', '#168272', '#c06129'


def read(name):
    with (ROOT / 'tables' / name).open(newline='') as f:
        return list(csv.DictReader(f))


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=190, bbox_inches='tight', facecolor='white')
    fig.savefig(OUT / f'{name}.pdf', bbox_inches='tight', facecolor='white',
                metadata={'Title': name.replace('_', ' '), 'Creator': 'Matplotlib'})
    plt.close(fig)


def routing():
    records = read('routing_profiles.csv')
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.5))
    names = [('clean', 'Discriminative preservation', BLUE, 'o'),
             ('mild', 'Mask robustness', GREEN, 's'),
             ('severe', 'Latent compensation', ORANGE, '^')]
    for branch, label, color, marker in names:
        rs = sorted((r for r in records if r['branch'] == branch),
                    key=lambda r: float(r['missing_rate']))
        x = [float(r['missing_rate']) * 100 for r in rs]
        axes[0].plot(x, [float(r['prior_weight_pct']) for r in rs], '--', color=color, lw=1.8)
        axes[0].plot(x, [float(r['gate_weight_pct']) for r in rs], color=color, marker=marker, lw=2, ms=5)
        axes[1].plot(x, [float(r['branch_accuracy_pct']) for r in rs], color=color, marker=marker, lw=2, ms=5)
    axes[0].set(title='A  Routing weights', ylabel='Weight (%)', ylim=(-3, 103))
    axes[1].set(title='B  Standalone branch accuracy', ylabel='Accuracy (%)', ylim=(25, 72))
    for ax in axes:
        ax.set_xticks([0, 25, 50, 75])
        ax.set_xlabel('Nominal missingness (%)')
        ax.grid(axis='y')
        ax.set_axisbelow(True)
    axes[0].legend(handles=[Line2D([0], [0], color='#354451', lw=2, label='Calibrated'),
                           Line2D([0], [0], color='#354451', lw=2, ls='--', label='Predefined')],
                   loc='center right', frameon=False, fontsize=9)
    fig.legend(handles=[Line2D([0], [0], color=c, marker=m, lw=2, label=l)
                        for _, l, c, m in names],
               loc='lower center', ncol=3, frameon=False, bbox_to_anchor=(.5, -.015))
    fig.suptitle('BNCI2014-001 · 9 subjects · 3 seeds per subject', fontsize=13, y=1.02)
    fig.subplots_adjust(bottom=.19, wspace=.25)
    save(fig, 'routing_profiles')


def accuracy_differences():
    settings = [
        ('routing', 'adaptive_vs_fixed', 'A  Adaptive routing − fixed fusion'),
        ('regional', 'trirouter_vs_dsf', 'B  Regional: TriRouter − DSF-CTNet'),
        ('bnci004', 'trirouter_vs_dsf', 'C  BNCI2014-004: TriRouter − DSF-CTNet'),
        ('physionet', 'trirouter_vs_dsf', 'D  PhysioNet subset: TriRouter − DSF-CTNet'),
        ('interpolation', 'trirouter_vs_interpolation', 'E  TriRouter − CTNet with interpolation'),
        ('bandpower_classification', 'with_vs_without_loss', 'F  Compensation branch: loss − no loss'),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(14.8, 8.1), sharey=True)
    for ax, (name, comparison, title) in zip(axes.flat, settings):
        rs = [r for r in read(f'{name}_comparison.csv')
              if r['comparison'] == comparison and not r['rate_key'].startswith('avg_')]
        subject_rows = read(f'{name}_subject_means.csv')
        xs, ys, sds = [], [], []
        from statistics import stdev
        for i, r in enumerate(rs):
            x = int(r['removed_channels']) if name == 'bnci004' else 100 * float(r['missing_rate'])
            diff = float(r['difference_pp'])
            differences = [float(s['difference_pp']) for s in subject_rows
                           if s['comparison'] == comparison and s['rate_key'] == r['rate_key']]
            sd = stdev(differences)
            xs.append(x); ys.append(diff); sds.append(sd)
            ax.errorbar(x, diff, yerr=sd, fmt='o', color=GREEN if diff >= 0 else ORANGE,
                        capsize=4, elinewidth=1.2, ms=6, zorder=3)
            ax.annotate(f'{diff:+.2f}', (x, diff), xytext=(7, 8), textcoords='offset points',
                        fontsize=9, color='#263442',
                        bbox={'facecolor': 'white', 'edgecolor': 'none', 'pad': .4, 'alpha': .9})
        ax.axhline(0, color='#687787', ls='--', lw=1)
        ax.set_title(title, loc='left', fontsize=10.3, pad=12)
        ax.set_xticks(xs)
        margin = .3 if name == 'bnci004' else 9
        ax.set_xlim(min(xs)-margin, max(xs)+margin)
        ax.set_ylim(-16, 21)
        ax.set_yticks([-15, -10, -5, 0, 5, 10, 15, 20])
        ax.set_xlabel('Electrodes removed (out of 3)' if name == 'bnci004' else 'Nominal missingness (%)')
        ax.grid(axis='y')
        ax.set_axisbelow(True)
    for ax in axes[:, 0]:
        ax.set_ylabel('Accuracy difference (percentage points)')
    fig.suptitle('Supplementary paired accuracy differences', fontsize=17, y=.99, weight='bold')
    fig.text(.5, .94, 'Subject means after averaging 3 seeds · Error bars: subject SD, not confidence intervals',
             ha='center', color='#566675', fontsize=11)
    fig.subplots_adjust(top=.86, hspace=.43, wspace=.18, bottom=.08)
    save(fig, 'accuracy_differences')


def bandpower():
    fig, axes = plt.subplots(1, 3, figsize=(12.8, 4.2))
    records = read('bandpower_quality.csv')
    for ax, metric, title, ylabel in [
        (axes[0], 'mae', 'A  Bandpower reconstruction error', 'MAE'),
        (axes[1], 'corr', 'B  Pooled reconstruction correlation', "Pearson's r"),
    ]:
        rs = sorted((r for r in records if r['metric'] == metric), key=lambda r: float(r['missing_rate']))
        x = [100 * float(r['missing_rate']) for r in rs]
        for key, label, color, marker in [('without_loss_mean', 'Without auxiliary loss', '#7c8792', 's'),
                                           ('with_loss_mean', 'With auxiliary loss', BLUE, 'o')]:
            ax.plot(x, [float(r[key]) for r in rs], color=color, marker=marker, lw=2, label=label)
        ax.set_title(title, loc='left', fontsize=10.1)
        ax.set_ylabel(ylabel)
        ax.set_xticks([25, 50, 75])
        ax.set_ylim((0, 1.35) if metric == 'mae' else (0, 1))
    rs = [r for r in read('bandpower_classification_comparison.csv') if not r['rate_key'].startswith('avg_')]
    x = [100 * float(r['missing_rate']) for r in rs]
    axes[2].plot(x, [float(r['reference_accuracy_pct']) for r in rs], color='#7c8792', marker='s', lw=2)
    axes[2].plot(x, [float(r['target_accuracy_pct']) for r in rs], color=BLUE, marker='o', lw=2)
    axes[2].set(title='C  Standalone branch classification', ylabel='Accuracy (%)', ylim=(35, 65))
    axes[2].title.set_fontsize(10.1)
    axes[2].set_xticks([0, 25, 50, 75])
    for ax in axes:
        ax.grid(axis='y'); ax.set_axisbelow(True)
        ax.set_xlabel('Nominal missingness (%)')
    fig.legend(*axes[0].get_legend_handles_labels(), loc='lower center', ncol=2, frameon=False)
    fig.suptitle('Auxiliary log-bandpower loss: reconstruction and decoding', fontsize=13, y=1.02)
    fig.subplots_adjust(bottom=.22, wspace=.29)
    save(fig, 'bandpower_diagnostic')


if __name__ == '__main__':
    routing()
    accuracy_differences()
    bandpower()
    print('Wrote three figures in PNG and PDF formats.')
