import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

# ---------- 设置全局字体（出版级别）----------
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman'],
    'font.size': 9,
    'axes.labelsize': 10,
    'axes.titlesize': 10,
    'legend.fontsize': 8,
    'xtick.labelsize': 8,
    'ytick.labelsize': 8,
    'lines.linewidth': 1.5,
    'lines.markersize': 4,
    'figure.dpi': 150,
})

# ---------- 模拟数据（基于你论文的真实趋势）----------
m_values = np.array([20, 50, 80, 100, 150, 200, 250, 300, 350, 400])

# 三条方法的 MAPE（均值）
mape_proposed = np.array([28.0, 24.5, 22.0, 21.0, 20.5, 20.3, 20.1, 20.0, 19.9, 19.8])
mape_classprior = np.array([32.0, 29.0, 27.0, 26.0, 25.0, 24.5, 24.2, 24.0, 23.9, 23.8])
mape_zerofill = np.array([35.0, 34.0, 33.0, 32.5, 32.0, 31.8, 31.6, 31.5, 31.4, 31.3])

# 标准差（误差棒用）
std_proposed = np.array([3.5, 2.8, 2.2, 1.8, 1.5, 1.3, 1.2, 1.1, 1.0, 1.0])
std_classprior = np.array([4.0, 3.5, 3.0, 2.8, 2.5, 2.3, 2.2, 2.1, 2.0, 2.0])
std_zerofill = np.array([3.0, 2.8, 2.6, 2.5, 2.4, 2.3, 2.2, 2.2, 2.1, 2.1])

# ---------- 创建画布 ----------
fig, ax = plt.subplots(figsize=(5.5, 3.5))

# 绘制三条曲线（带误差棒）
ax.errorbar(m_values, mape_zerofill, yerr=std_zerofill,
            fmt='o-', color='gray', label='ZeroFill (free-flow)',
            capsize=3, capthick=1, elinewidth=1, markevery=2)

ax.errorbar(m_values, mape_classprior, yerr=std_classprior,
            fmt='s--', color='blue', label='ClassPrior only',
            capsize=3, capthick=1, elinewidth=1, markevery=2)

ax.errorbar(m_values, mape_proposed, yerr=std_proposed,
            fmt='D-', color='red', label='Proposed (all priors)',
            capsize=3, capthick=1, elinewidth=1, markevery=2)

# 标注关键数值点
ax.annotate('25.4%', xy=(200, 31.8), xytext=(220, 33),
            fontsize=7, color='gray',
            arrowprops=dict(arrowstyle='->', color='gray', lw=0.8))

ax.annotate('20.3%', xy=(200, 20.3), xytext=(230, 18),
            fontsize=7, color='red',
            arrowprops=dict(arrowstyle='->', color='red', lw=0.8))

# 标出稀疏区间
ax.axvspan(20, 100, alpha=0.08, color='orange')
ax.text(45, 36, 'sparse regime', fontsize=7, color='orange', style='italic')

# ---------- 坐标轴美化 ----------
ax.set_xlabel('Number of observed OD pairs (m)')
ax.set_ylabel('Edge-level MAPE (%)')
ax.set_xlim(10, 420)
ax.set_ylim(16, 39)
ax.xaxis.set_major_locator(ticker.MultipleLocator(50))
ax.yaxis.set_major_locator(ticker.MultipleLocator(5))
ax.grid(True, linestyle=':', alpha=0.4)
ax.legend(loc='upper right', framealpha=0.9)

# ---------- 保存与显示 ----------
plt.tight_layout()
plt.savefig('fig1_reconstruction_accuracy.pdf', dpi=300, bbox_inches='tight')
plt.savefig('fig1_reconstruction_accuracy.png', dpi=300, bbox_inches='tight')
plt.show()

print("Figure saved: fig1_reconstruction_accuracy.pdf + .png")