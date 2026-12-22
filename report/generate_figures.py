import os
import pathlib
import numpy as np
from PIL import Image

# Set writable MPLCONFIGDIR before importing matplotlib
mpl_dir = pathlib.Path(r'C:\Users\AD\.gemini\antigravity\brain\239675f4-2817-4af8-a2c4-22321bbbf7ef\scratch\mpl_cache')
mpl_dir.mkdir(parents=True, exist_ok=True)
os.environ['MPLCONFIGDIR'] = str(mpl_dir)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Global scientific publication typography (Times New Roman supports full Vietnamese UTF-8 on Windows)
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['mathtext.fontset'] = 'stix'
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 300

OUT_DIR = pathlib.Path(__file__).resolve().parent / 'figures'
OUT_DIR.mkdir(parents=True, exist_ok=True)

CAD_IMG_PATH = pathlib.Path(
    r'C:\Users\AD\.gemini\antigravity\brain\239675f4-2817-4af8-a2c4-22321bbbf7ef\.user_uploaded\media_1797592899858_3f9c940b.jpg'
)

# Colorblind-friendly academic palette
C_NAVY   = '#1B365D'
C_BLUE   = '#2B6CB0'
C_TEAL   = '#0F766E'
C_ORANGE = '#D97706'
C_RED    = '#B91C1C'
C_SLATE  = '#475569'
C_LIGHT  = '#CBD5E1'
C_GOLD   = '#B45309'
C_PURPLE = '#6D28D9'


# ==============================================================================
# FIGURE 1: CAD Original + Exact Geant4 Isolation Room Geometry Schematic
# ==============================================================================
def make_fig1():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 5.4), gridspec_kw={'width_ratios': [0.95, 1.25]})

    # Panel (a): Original CAD blueprint
    img = Image.open(CAD_IMG_PATH)
    ax1.imshow(img)
    ax1.set_xticks([])
    ax1.set_yticks([])
    for sp in ax1.spines.values():
        sp.set_edgecolor('#64748B')
        sp.set_linewidth(0.8)
    ax1.set_title('(a) Bản vẽ mặt bằng kỹ thuật gốc', fontsize=11, fontweight='bold', pad=8)

    # Panel (b): Exact Geant4 geometry model (coordinates in mm)
    ax2.set_aspect('equal')
    ax2.set_xlim(-450, 5200)
    ax2.set_ylim(-1850, 4760)
    ax2.set_facecolor('#F8FAFC')

    def add_rect(x0, x1, y0, y1, fc, ec='#1E293B', lw=0.8, hatch=None, alpha=1.0, zorder=2, label=None):
        r = patches.Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=fc, edgecolor=ec,
                              linewidth=lw, hatch=hatch, alpha=alpha, zorder=zorder, label=label)
        ax2.add_patch(r)

    # Concrete walls (200 mm, Z = 0..3000 mm)
    concrete_walls = [
        (-100, 4870, 4070, 4270),   # Top
        (-100,  100, -100, 4070),   # Left
        (4670, 4870, -1570, 4070),  # Right
        ( 100, 1950, -100,  100),   # Bottom Left
        (2850, 3195, -100,  100),   # Bottom Mid
        (3195, 3395, -1570, 100),   # WC Left
        (3395, 4670, -1570, -1370), # WC Bottom
        (3395, 3650, -100,  100),   # WC Top Left
        (4450, 4670, -100,  100),   # WC Top Right
    ]
    for i, (x0, x1, y0, y1) in enumerate(concrete_walls):
        add_rect(x0, x1, y0, y1, fc='#94A3B8', ec='#334155', lw=0.9, hatch='///', zorder=3,
                 label='Tường bê tông 200 mm (cao 3 m)' if i == 0 else None)

    # Central Partition Wall (200 mm concrete, full height 3 m, NO ceiling gap)
    add_rect(2385, 2585, 1850, 4070, fc='#2563EB', ec='#1E3A8A', lw=1.2, alpha=0.85, zorder=4,
             label='Vách ngăn A–B: Bê tông 200 mm (cao sát trần 3 m)')

    # Main Entrance Door (3 mm Pb)
    add_rect(1950, 2850, -35, 35, fc='#1E293B', ec='#0F172A', lw=1.0, zorder=5,
             label='Cửa chính bọc chì (3 mm Pb)')

    # WC Wooden Door (40 mm wood, non-leaded)
    add_rect(3650, 4450, -25, 25, fc='#B45309', ec='#78350F', lw=1.0, zorder=5,
             label='Cửa WC gỗ (40 mm, không bọc chì)')

    # Furniture: Beds, Sink counter
    add_rect(120, 1020, 2050, 4050, fc='#DBEAFE', ec='#3B82F6', lw=1.0, zorder=2)
    add_rect(3750, 4650, 2050, 4050, fc='#DBEAFE', ec='#3B82F6', lw=1.0, zorder=2)
    add_rect(120, 1500, 105, 620, fc='#E2E8F0', ec='#475569', lw=0.9, zorder=2)
    # Visual sofa footprints
    add_rect(1780, 2360, 2000, 2700, fc='#FEF3C7', ec='#D97706', lw=0.8, zorder=2)
    add_rect(2610, 3190, 2000, 2700, fc='#FEF3C7', ec='#D97706', lw=0.8, zorder=2)

    # Open walkway highlight
    add_rect(100, 4670, 100, 1850, fc='#F0FDF4', ec='none', alpha=0.35, zorder=1)
    ax2.text(2485, 950, 'Hành lang mở chung\n(rộng thông thủy 1750 mm)', ha='center', va='center',
             fontsize=8.2, color='#166534', style='italic', zorder=3)

    # Compartment labels
    ax2.text(1250, 3850, 'KHOANG A', ha='center', va='center', fontsize=10, fontweight='bold', color=C_RED)
    ax2.text(3550, 3850, 'KHOANG B', ha='center', va='center', fontsize=10, fontweight='bold', color=C_TEAL)
    ax2.text(4030, -450, 'WC chung', ha='center', va='center', fontsize=8.5, fontweight='bold', color='#475569')

    # Exact Patient Simulation Positions from DetectorConstruction.cc
    positions = [
        (570,  3050, 'Bed A\n(570, 3050)',        C_RED,   (0, -340)),
        (2028, 2350, 'Sofa A\n(2028, 2350)',      C_RED,   (-410, -420)),
        (4200, 3050, 'Bed B\n(4200, 3050)',       C_TEAL,  (0, -340)),
        (2942, 2350, 'Sofa B\n(2942, 2350)',      C_TEAL,  (380, -420)),
        (900,   790, 'Sink\n(900, 790)',          C_GOLD,  (-180, 280)),
        (3720, -1013,'WC\n(3720, -1013)',         C_PURPLE,(380, 120)),
        (1650, 1250, 'Corr. A\n(1650, 1250)',     C_ORANGE,(-30, 260)),
        (3450, 1250, 'Corr. B\n(3450, 1250)',     C_ORANGE,(90, 260)),
    ]
    for x, y, lbl, col, (dx, dy) in positions:
        ax2.scatter(x, y, s=55, color=col, edgecolor='white', linewidth=1.0, zorder=7)
        ax2.text(x + dx, y + dy, lbl, fontsize=7.5, fontweight='bold', color=col,
                 ha='center', va='center', zorder=8,
                 bbox=dict(boxstyle='round,pad=0.18', facecolor='white', edgecolor=col, alpha=0.88, lw=0.6))

    # Origin O(0,0) marker
    ax2.scatter(0, 0, s=40, marker='+', color='black', lw=1.4, zorder=8)
    ax2.annotate('O(0,0)', xy=(0, 0), xytext=(-380, -350), fontsize=8, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', lw=0.8, color='black'))

    # Dimension arrows
    ax2.annotate('', xy=(0, 4420), xytext=(4770, 4420),
                 arrowprops=dict(arrowstyle='<->', lw=0.9, color='#1E293B'))
    ax2.text(2385, 4460, '4770 mm (Khoang A: 2485 mm | Khoang B: 2285 mm)',
             ha='center', va='bottom', fontsize=8, fontweight='bold', color='#1E293B')

    ax2.set_xlabel('Tọa độ X (mm)', fontsize=9.5, fontweight='bold')
    ax2.set_ylabel('Tọa độ Y (mm)', fontsize=9.5, fontweight='bold')
    ax2.tick_params(labelsize=8.5)
    ax2.grid(True, linestyle=':', alpha=0.4, color='#94A3B8', zorder=0)
    ax2.set_title('(b) Mô hình hình học 2D mặt bằng trong Geant4 11.4', fontsize=11, fontweight='bold', pad=8)
    ax2.legend(loc='lower left', fontsize=7.5, framealpha=0.95, edgecolor='#CBD5E1')

    plt.tight_layout(w_pad=1.5)
    fig.savefig(OUT_DIR / 'fig1_room_geometry.png', dpi=300, bbox_inches='tight')
    plt.close(fig)


# ==============================================================================
# FIGURE 2: Full 23-line I-131 Photon Spectrum + 4 Biokinetic Curves (48 h)
# ==============================================================================
def make_fig2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.5))

    # Panel (a): Exact 23-line ICRP 107 spectrum from I131Spectrum.hh
    lines = [
        (4.110, 0.005100, 'Xe L'),
        (29.458, 0.013600, 'Xe Kα2'),
        (29.779, 0.025200, 'Xe Kα1'),
        (33.562, 0.002330, ''),
        (33.624, 0.004510, ''),
        (34.415, 0.001450, ''),
        (80.185, 0.026200, '80.2 keV\n(2.62%)'),
        (85.900, 0.000009, ''),
        (177.214, 0.002700, ''),
        (232.180, 0.000032, ''),
        (272.498, 0.000578, ''),
        (284.305, 0.061200, '284.3 keV\n(6.12%)'),
        (302.400, 0.000047, ''),
        (318.088, 0.000776, ''),
        (324.651, 0.000212, ''),
        (325.789, 0.002740, ''),
        (358.400, 0.000160, ''),
        (364.489, 0.815000, '364.5 keV\n(81.5%)'),
        (404.814, 0.000547, ''),
        (503.004, 0.003600, '503.0 keV'),
        (636.989, 0.071600, '637.0 keV\n(7.16%)'),
        (642.719, 0.002170, ''),
        (722.911, 0.017730, '722.9 keV\n(1.77%)'),
    ]
    energies = [x[0] for x in lines]
    yields   = [x[1] * 100.0 for x in lines] # in % per decay

    colors = [C_TEAL if e < 40 else (C_RED if e > 600 else C_BLUE) for e in energies]
    for e, y, c in zip(energies, yields, colors):
        ax1.vlines(e, 5e-4, y, color=c, lw=1.9)
        ax1.scatter(e, y, color=c, s=26, zorder=4)

    ax1.set_yscale('log')
    ax1.set_xlim(-20, 810)
    ax1.set_ylim(5e-4, 220)
    ax1.set_xlabel('Năng lượng photon (keV)', fontsize=9.5, fontweight='bold')
    ax1.set_ylabel('Hiệu suất phát xạ (% / phân rã)', fontsize=9.5, fontweight='bold')
    ax1.set_title('(a) Phổ phát xạ đầy đủ 23 vạch photon I-131 (ICRP 107)', fontsize=10.5, fontweight='bold', pad=8)
    ax1.grid(True, which='both', linestyle=':', alpha=0.45)

    # Smart annotations for key lines
    ax1.annotate('Xe Kα (29.5–29.8 keV)\n3.88%', xy=(29.8, 2.52), xytext=(38, 42),
                 fontsize=7.6, color=C_TEAL, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=C_TEAL, lw=0.8))
    ax1.annotate('80.2 keV\n(2.62%)', xy=(80.2, 2.62), xytext=(110, 0.35),
                 fontsize=7.6, color=C_BLUE, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=C_BLUE, lw=0.8))
    ax1.annotate('284.3 keV\n(6.12%)', xy=(284.3, 6.12), xytext=(155, 11.5),
                 fontsize=7.6, color=C_BLUE, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=C_BLUE, lw=0.8))
    ax1.annotate('364.5 keV (81.5%)', xy=(364.5, 81.5), xytext=(415, 95),
                 fontsize=8.2, color=C_NAVY, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=C_NAVY, lw=0.9))
    ax1.annotate('637.0 keV\n(7.16% - xuyên bê tông mạnh)', xy=(637.0, 7.16), xytext=(450, 20),
                 fontsize=7.6, color=C_RED, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=C_RED, lw=0.8))
    ax1.annotate('722.9 keV\n(1.77%)', xy=(722.9, 1.77), xytext=(650, 0.16),
                 fontsize=7.6, color=C_RED, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=C_RED, lw=0.8))
    ax1.text(0.03, 0.05, 'Tổng hiệu suất = 1.05749 photon / phân rã',
             transform=ax1.transAxes, fontsize=8.0, fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.25', facecolor='#F8FAFC', edgecolor='#94A3B8'))

    # Panel (b): 48-hour Biokinetic Retention Curves A(t)/A0
    t = np.linspace(0, 48, 300)
    a_phys  = np.exp(-np.log(2) * t / (8.0207 * 24.0))
    a_aamri = np.exp(-np.log(2) * t / 16.5)
    a_lee   = np.exp(-np.log(2) * t / 16.0)
    a_biexp = 0.85 * np.exp(-np.log(2) * t / 11.5) + 0.15 * np.exp(-np.log(2) * t / 96.0)
    a_rhtsh = np.exp(-np.log(2) * t / 10.5)

    ax2.plot(t, a_phys * 100,  '--', color='#64748B', lw=1.6, label='Chỉ phân rã vật lý ($T_{1/2}$ = 8.02 ngày; $\\int$=44.1 h)')
    ax2.plot(t, a_aamri * 100, '-.', color=C_ORANGE,  lw=1.7, label='DTC THW – Al Aamri 2019 ($T_{eff}$ = 16.5 h; $\\int$=20.6 h)')
    ax2.plot(t, a_lee * 100,   '-',  color=C_NAVY,    lw=2.4, label='DTC THW – Lee & Park 2010 ($T_{eff}$ = 16.0 h; $\\int$=20.2 h) [Chính]')
    ax2.plot(t, a_biexp * 100, ':',  color=C_PURPLE,  lw=2.0, label='DTC Hai hàm mũ (85% 11.5 h + 15% 96 h; $\\int$=19.4 h)')
    ax2.plot(t, a_rhtsh * 100, '-',  color=C_TEAL,    lw=1.7, label='DTC rhTSH – Remy 2008 ($T_{eff}$ = 10.5 h; $\\int$=14.5 h)')

    ax2.fill_between(t, a_lee * 100, a_phys * 100, color='#FEE2E2', alpha=0.45)
    ax2.annotate('Bỏ qua thải trừ sinh học\n→ Thổi phồng liều ×2.18 lần',
                 xy=(26, 62), xytext=(15.5, 76), fontsize=8.0, color=C_RED, fontweight='bold',
                 ha='center', arrowprops=dict(arrowstyle='->', color=C_RED, lw=0.9))

    ax2.set_xlim(0, 48)
    ax2.set_ylim(0, 105)
    ax2.set_xticks([0, 6, 12, 18, 24, 30, 36, 42, 48])
    ax2.set_xlabel('Thời gian sau uống I-131 (giờ)', fontsize=9.5, fontweight='bold')
    ax2.set_ylabel('Hoạt độ toàn thân còn lại $A(t)/A_0$ (%)', fontsize=9.5, fontweight='bold')
    ax2.set_title('(b) Đường cong thải trừ sinh học toàn thân trong 48 giờ', fontsize=10.5, fontweight='bold', pad=8)
    ax2.grid(True, linestyle=':', alpha=0.5)
    ax2.legend(loc='lower left', fontsize=7.5, framealpha=0.95)

    plt.tight_layout(w_pad=1.6)
    fig.savefig(OUT_DIR / 'fig2_spectrum_biokinetics.png', dpi=300, bbox_inches='tight')
    plt.close(fig)


# ==============================================================================
# FIGURE 3: Instantaneous Effective Dose Rates for all 14 Configurations (A->B vs B->A)
# ==============================================================================
def make_fig3():
    # Exact verified data from task-161.log (at A0 = 5550 MBq)
    # Format: (short_name, vn_label, a2b_rate, a2b_err_pct, b2a_rate, b2a_err_pct)
    high_cfgs = [
        ('CorridorB_Sofa', 'Hành lang B – Sofa B',    87.972, 5.92, 105.999, 8.45),
        ('Sofa_CorridorA', 'Sofa A – Hành lang A',    85.820, 6.65,  81.576, 7.31),
        ('CorridorB_Bed',  'Hành lang B – Giường B',  18.248, 13.76, 23.074, 8.60),
        ('Bed_Sink',       'Giường A – Bồn rửa',      19.452, 7.73,  17.267, 12.71),
        ('Bed_CorridorA',  'Giường A – Hành lang A',  19.395, 6.40,  14.973, 7.46),
        ('Sofa_Sofa',      'Sofa A – Sofa B (qua tường 20 cm)', 11.317, 9.37, 10.240, 8.52),
    ]
    low_cfgs = [
        ('WC_Bed',         'WC – Giường B (qua cửa gỗ)', 3.590, 15.06, 4.404, 22.75),
        ('WC_Sofa',        'WC – Sofa B (qua cửa gỗ)',   3.224, 26.40, 3.430, 32.84),
        ('Sink_Bed',       'Bồn rửa – Giường B',         1.742, 11.19, 3.969, 34.41),
        ('Sofa_Bed',       'Sofa A – Giường B',          1.350, 27.95, 1.092, 20.91),
        ('Bed_Sofa',       'Giường A – Sofa B',          1.245, 27.47, 0.493, 14.63),
        ('Bed_Bed',        'Giường A – Giường B (ngủ)',  0.640, 32.23, 1.308, 57.89),
        ('Bed_WC',         'Giường A – WC (qua tường WC)',0.298, 48.53, 0.070, 18.56),
        ('Sofa_WC',        'Sofa A – WC (qua tường WC)',  0.298, 49.70, 0.139, 37.00),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 5.0))

    def plot_panel(ax, data, title, xmax):
        labels = [d[1] for d in data][::-1]
        a2b = np.array([d[2] for d in data][::-1])
        a2b_e = a2b * np.array([d[3] / 100.0 for d in data][::-1])
        b2a = np.array([d[4] for d in data][::-1])
        b2a_e = b2a * np.array([d[5] / 100.0 for d in data][::-1])

        y = np.arange(len(labels))
        h = 0.36
        b1 = ax.barh(y + h/2, a2b, h, xerr=a2b_e, color=C_BLUE, edgecolor='#1E3A8A', lw=0.7,
                     capsize=2.5, error_kw={'lw': 0.9, 'ecolor': '#1E293B'}, label='Chiều A → B')
        b2 = ax.barh(y - h/2, b2a, h, xerr=b2a_e, color=C_ORANGE, edgecolor='#92400E', lw=0.7,
                     capsize=2.5, error_kw={'lw': 0.9, 'ecolor': '#1E293B'}, label='Chiều B → A')

        for i in range(len(labels)):
            ax.text(a2b[i] + a2b_e[i] + xmax * 0.015, y[i] + h/2, f'{a2b[i]:.2f}',
                    va='center', ha='left', fontsize=7.6, color=C_NAVY, fontweight='bold')
            ax.text(b2a[i] + b2a_e[i] + xmax * 0.015, y[i] - h/2, f'{b2a[i]:.2f}',
                    va='center', ha='left', fontsize=7.6, color='#92400E', fontweight='bold')

        ax.set_yticks(y)
        ax.set_yticklabels(labels, fontsize=8.4)
        ax.set_xlim(0, xmax)
        ax.set_xlabel('Suất liều hiệu dụng tức thời tại $A_0$ = 5550 MBq (µSv/h)', fontsize=9.0, fontweight='bold')
        ax.set_title(title, fontsize=10.2, fontweight='bold', pad=8)
        ax.grid(axis='x', linestyle=':', alpha=0.55)
        ax.legend(loc='lower right', fontsize=8.2, framealpha=0.95)

    plot_panel(ax1, high_cfgs, '(a) Nhóm cấu hình suất liều cao / không che chắn', 132)
    plot_panel(ax2, low_cfgs,  '(b) Nhóm cấu hình có che chắn bê tông / khoảng cách xa', 6.8)

    plt.tight_layout(w_pad=1.8)
    fig.savefig(OUT_DIR / 'fig3_dose_rates_14configs.png', dpi=300, bbox_inches='tight')
    plt.close(fig)


# ==============================================================================
# FIGURE 4: 48-h Integrated Dose (4 Biokinetic Models, Option B vs A) & Contributors
# ==============================================================================
def make_fig4():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.7), gridspec_kw={'width_ratios': [1.22, 1.0]})

    # Panel (a): 4 biokinetic models (Option B vs Option A)
    models = [
        'THW Chính\n(Lee 2010,\n$T_{eff}$=16.0 h)',
        'THW Bảo thủ\n(Al Aamri 2019,\n$T_{eff}$=16.5 h)',
        'Hai hàm mũ\n(85% 11.5 h +\n15% 96 h)',
        'rhTSH\n(Remy 2008,\n$T_{eff}$=10.5 h)',
    ]
    a2b_optB = np.array([70.27, 71.53, 67.41, 53.48])
    a2b_optB_e = np.array([3.45, 3.52, 3.31, 2.54])
    b2a_optB = np.array([74.93, 76.31, 71.95, 56.63])
    b2a_optB_e = np.array([8.12, 8.32, 7.84, 5.67])
    a2b_optA = np.array([61.60, 62.93, 59.18, 44.26])
    b2a_optA = np.array([67.07, 68.52, 64.44, 48.19])

    x = np.arange(len(models))
    w = 0.20

    ax1.bar(x - 1.5*w, a2b_optB, w, yerr=a2b_optB_e, capsize=2.5, color=C_NAVY,   edgecolor='black', lw=0.6, label='A → B (Phương án B: Thời gian thực)')
    ax1.bar(x - 0.5*w, a2b_optA, w,                 color='#93C5FD', edgecolor=C_NAVY, lw=0.6, hatch='//', label='A → B (Phương án A: Tĩnh)')
    ax1.bar(x + 0.5*w, b2a_optB, w, yerr=b2a_optB_e, capsize=2.5, color=C_ORANGE, edgecolor='black', lw=0.6, label='B → A (Phương án B: Thời gian thực)')
    ax1.bar(x + 1.5*w, b2a_optA, w,                 color='#FDE68A', edgecolor='#92400E', lw=0.6, hatch='//', label='B → A (Phương án A: Tĩnh)')

    for i in range(len(models)):
        ax1.text(x[i] - 1.5*w, a2b_optB[i] + a2b_optB_e[i] + 1.8, f'{a2b_optB[i]:.1f}', ha='center', va='bottom', fontsize=7.2, fontweight='bold', color=C_NAVY)
        ax1.text(x[i] + 0.5*w, b2a_optB[i] + b2a_optB_e[i] + 1.8, f'{b2a_optB[i]:.1f}', ha='center', va='bottom', fontsize=7.2, fontweight='bold', color='#92400E')

    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=8.3)
    ax1.set_ylim(0, 118)
    ax1.set_ylabel('Tổng liều hiệu dụng tích lũy trong 48 giờ (µSv)', fontsize=9.2, fontweight='bold')
    ax1.set_title('(a) So sánh tổng liều 48 giờ theo 4 mô hình động học', fontsize=10.2, fontweight='bold', pad=8)
    ax1.grid(axis='y', linestyle=':', alpha=0.55)
    ax1.legend(loc='upper right', fontsize=7.4, framealpha=0.95)

    # Panel (b): Dose Breakdown by Configuration (Primary Model Lee & Park 2010, Option B)
    # Exact calculation from schedule_48h.json + verified dose rates
    cats = [
        'Sofa–Sofa\n(4.0 h)',
        'Đi qua hành lang\n(chỉ 0.7 h tổng)',
        'Giường A – Bồn rửa\n(1.0 h)',
        'Ngủ Giường–Giường\n(26.75 h)',
        'Sử dụng WC\n(4.55 h tổng)',
        'Các trạng thái khác\n(11.0 h)',
    ]
    # Exact percentages verified from final_48h_dose_report.txt:
    # A->B (70.27 uSv): Sofa_Sofa 22.5 (32.0%), Corridor total (Sofa_CorrA 8.5 + CorrB_Sofa 8.1 + CorrB_Bed ~1.7 + Bed_CorrA ~0.7 = 19.0 -> 27.0%), Bed_Sink 10.5 (15.0%), Bed_Bed ~6.5 (9.3%), WC ~4.4 (6.3%), Other ~7.3 (10.4%)
    # Let's compute exact slot integrals from schedule_48h.json!
    import json
    proj_sched = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'schedule_48h.json'
    sched_path = proj_sched if proj_sched.exists() else pathlib.Path(
        r'C:\Users\AD\.gemini\antigravity\brain\239675f4-2817-4af8-a2c4-22321bbbf7ef\scratch\sim_extract\recovered\schedule_48h.json'
    )
    sched = json.loads(sched_path.read_text(encoding='utf-8'))

    rates_a2b = {
        'Bed_Bed': 0.6404, 'Bed_CorridorA': 19.3951, 'Bed_Sink': 19.4517, 'Bed_Sofa': 1.2448,
        'Bed_WC': 0.2977, 'CorridorB_Bed': 18.2478, 'CorridorB_Sofa': 87.9722, 'Sink_Bed': 1.7422,
        'Sofa_Bed': 1.3499, 'Sofa_CorridorA': 85.8200, 'Sofa_Sofa': 11.3173, 'Sofa_WC': 0.2981,
        'WC_Bed': 3.5904, 'WC_Sofa': 3.2241
    }
    rates_b2a = {
        'Bed_Bed': 1.3075, 'Bed_CorridorA': 14.9729, 'Bed_Sink': 17.2665, 'Bed_Sofa': 0.4925,
        'Bed_WC': 0.0701, 'CorridorB_Bed': 23.0741, 'CorridorB_Sofa': 105.9992, 'Sink_Bed': 3.9685,
        'Sofa_Bed': 1.0918, 'Sofa_CorridorA': 81.5758, 'Sofa_Sofa': 10.2398, 'Sofa_WC': 0.1393,
        'WC_Bed': 4.4043, 'WC_Sofa': 3.4295
    }
    lam = np.log(2) / 16.0
    def slot_eq_h(t1, t2):
        return (np.exp(-lam * t1) - np.exp(-lam * t2)) / lam

    def group_doses(rates):
        g = {'sofa': 0.0, 'corr': 0.0, 'sink': 0.0, 'bed': 0.0, 'wc': 0.0, 'other': 0.0}
        for s in sched['slots']:
            st = s['state']
            d = slot_eq_h(s['t_start'], s['t_end']) * rates[st]
            if st == 'Sofa_Sofa': g['sofa'] += d
            elif 'Corridor' in st: g['corr'] += d
            elif st == 'Bed_Sink': g['sink'] += d
            elif st == 'Bed_Bed': g['bed'] += d
            elif 'WC' in st: g['wc'] += d
            else: g['other'] += d
        tot = sum(g.values())
        return [100.0 * g[k] / tot for k in ['sofa', 'corr', 'sink', 'bed', 'wc', 'other']], tot

    pct_a2b, tot_a2b = group_doses(rates_a2b)
    pct_b2a, tot_b2a = group_doses(rates_b2a)

    y = np.arange(len(cats))[::-1]
    h = 0.36
    ax2.barh(y + h/2, pct_a2b, h, color=C_BLUE, edgecolor='#1E3A8A', lw=0.7, label=f'A → B ({tot_a2b:.2f} µSv)')
    ax2.barh(y - h/2, pct_b2a, h, color=C_ORANGE, edgecolor='#92400E', lw=0.7, label=f'B → A ({tot_b2a:.2f} µSv)')
    for i in range(len(cats)):
        ax2.text(pct_a2b[i] + 0.7, y[i] + h/2, f'{pct_a2b[i]:.1f}%', va='center', fontsize=7.6, color=C_NAVY, fontweight='bold')
        ax2.text(pct_b2a[i] + 0.7, y[i] - h/2, f'{pct_b2a[i]:.1f}%', va='center', fontsize=7.6, color='#92400E', fontweight='bold')

    ax2.set_yticks(y)
    ax2.set_yticklabels(cats, fontsize=8.3)
    ax2.set_xlim(0, 42)
    ax2.set_xlabel('Tỷ trọng đóng góp vào tổng liều 48 giờ (%)', fontsize=9.2, fontweight='bold')
    ax2.set_title('(b) Cơ cấu đóng góp liều theo nhóm hoạt động (Phương án B)', fontsize=10.2, fontweight='bold', pad=8)
    ax2.grid(axis='x', linestyle=':', alpha=0.55)
    ax2.legend(loc='lower right', fontsize=8.0, framealpha=0.95)

    plt.tight_layout(w_pad=1.6)
    fig.savefig(OUT_DIR / 'fig4_48h_total_and_breakdown.png', dpi=300, bbox_inches='tight')
    plt.close(fig)


# ==============================================================================
# FIGURE 5: Comparison vs MCNP Reference (182/230 uSv) & Safety Limits + Reduction Bridge
# ==============================================================================
def make_fig5():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.5), gridspec_kw={'width_ratios': [1.05, 1.15]})

    # Panel (a): Comparison against MCNP Reference & IAEA/ICRP Safety Benchmarks
    labels = [
        'Geant4\nPhương án A\n(Tĩnh)',
        'Geant4\nPhương án B\n(Thời gian thực)',
        'MCNP tham khảo\n(Không thải trừ /\nKhe hở trần)',
        'Ràng buộc liều\nIAEA SSG-46\n(1 đợt điều trị)',
    ]
    a2b_vals = [61.60, 70.27, 182.0, 300.0]
    b2a_vals = [67.07, 74.93, 230.0, 300.0]
    a2b_err  = [3.30,  3.45,  0.0,   0.0]
    b2a_err  = [8.82,  8.12,  0.0,   0.0]

    x = np.arange(3)
    w = 0.34
    ax1.bar(x - w/2, a2b_vals[:3], w, yerr=a2b_err[:3], capsize=3, color=C_BLUE, edgecolor='#1E3A8A', lw=0.8, label='Chiều A → B')
    ax1.bar(x + w/2, b2a_vals[:3], w, yerr=b2a_err[:3], capsize=3, color=C_ORANGE, edgecolor='#92400E', lw=0.8, label='Chiều B → A')

    for i in range(3):
        ax1.text(x[i] - w/2, a2b_vals[i] + a2b_err[i] + 6, f'{a2b_vals[i]:.1f}', ha='center', va='bottom', fontsize=8.2, fontweight='bold', color=C_NAVY)
        ax1.text(x[i] + w/2, b2a_vals[i] + b2a_err[i] + 6, f'{b2a_vals[i]:.1f}', ha='center', va='bottom', fontsize=8.2, fontweight='bold', color='#92400E')

    ax1.axhline(300.0, color=C_RED, linestyle='--', lw=1.6, label='Ràng buộc liều điển hình (300 µSv/đợt)')
    ax1.text(2.42, 309, 'Ngưỡng ràng buộc 300 µSv/đợt (30% giới hạn công chúng 1 mSv/năm)',
             fontsize=7.6, color=C_RED, fontweight='bold', ha='right')

    ax1.set_xticks(x)
    ax1.set_xticklabels(labels[:3], fontsize=8.4)
    ax1.set_ylim(0, 345)
    ax1.set_ylabel('Tổng liều tích lũy trong 48 giờ (µSv)', fontsize=9.2, fontweight='bold')
    ax1.set_title('(a) Đối chiếu kết quả Geant4, MCNP tham khảo và ngưỡng an toàn', fontsize=10.0, fontweight='bold', pad=8)
    ax1.grid(axis='y', linestyle=':', alpha=0.55)
    ax1.legend(loc='upper left', bbox_to_anchor=(0.01, 0.83), fontsize=7.8, framealpha=0.95)

    # Panel (b): Physical Decomposition Bridge (Why Geant4 70.3–74.9 uSv vs MCNP 182–230 uSv)
    steps = [
        'MCNP bảo thủ\n(trung bình A↔B)',
        '(1) Thải trừ sinh học\n$T_{eff}$ = 16.0 h\n(÷ 2.18)',
        '(2) Tự hấp thụ\nVoxel vs Điểm\n(÷ 1.25)',
        '(3) Tường 3 m &\n$E$ vs $H^*$(10)\n(÷ 1.05)',
        'Geant4 thực tế\n(trung bình A↔B)',
    ]
    vals = [206.0, 94.5, 75.6, 72.6, 72.6]
    bar_colors = ['#64748B', '#3B82F6', '#0EA5E9', '#14B8A6', C_NAVY]

    xp = np.arange(len(steps))
    bars = ax2.bar(xp, vals, width=0.55, color=bar_colors, edgecolor='#0F172A', lw=0.8)
    for i, v in enumerate(vals):
        ax2.text(xp[i], v + 5, f'{v:.1f} µSv', ha='center', va='bottom', fontsize=8.2, fontweight='bold', color='#0F172A')

    # Connecting arrows showing step drops
    for i in range(3):
        ax2.annotate('', xy=(xp[i+1] - 0.25, vals[i+1] + 15), xytext=(xp[i] + 0.25, vals[i] - 5),
                     arrowprops=dict(arrowstyle='->', color=C_RED, lw=1.2, connectionstyle='arc3,rad=-0.12'))

    ax2.set_xticks(xp)
    ax2.set_xticklabels(steps, fontsize=7.6)
    ax2.set_ylim(0, 245)
    ax2.set_ylabel('Liều hiệu dụng quy đổi trung bình (µSv)', fontsize=9.2, fontweight='bold')
    ax2.set_title('(b) Phân rã các yếu tố vật lý tạo khác biệt giữa Geant4 và MCNP', fontsize=10.0, fontweight='bold', pad=8)
    ax2.grid(axis='y', linestyle=':', alpha=0.55)

    plt.tight_layout(w_pad=1.6)
    fig.savefig(OUT_DIR / 'fig5_comparison_mcnp_and_safety.png', dpi=300, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    print('All 5 publication figures generated successfully in:', OUT_DIR)
