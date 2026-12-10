import glob
import os

import matplotlib.pyplot as plt
import pandas as pd

# ---------- 配置 ----------
BASE_DIR = r"E:\Sumo\result\202611"
os.chdir(BASE_DIR)

# ---------- 解析文件名 ----------
def parse_filename(fname):
    # 文件名格式: tripinfo_dur{1800|3600|7200}_p{20|50|100|150|300}.csv
    base = os.path.basename(fname)
    parts = base.replace('.csv','').split('_')
    dur = int(parts[1].replace('dur',''))
    p = int(parts[2].replace('p',''))
    return dur, p

# ---------- 读取并汇总 ----------
results = []
for f in sorted(glob.glob("tripinfo_*.csv")):
    dur, p = parse_filename(f)
    df = pd.read_csv(f, sep=',', skipinitialspace=True)
    
    # 关键字段
    avg_duration = df['duration'].mean()
    avg_waitingTime = df['waitingTime'].mean()
    avg_timeLoss = df['timeLoss'].mean()
    count = len(df)
    
    results.append({
        'duration': dur,
        'interval': p,
        'avg_duration': round(avg_duration, 2),
        'avg_waitingTime': round(avg_waitingTime, 2),
        'avg_timeLoss': round(avg_timeLoss, 2),
        'vehicle_count': count
    })

df_summary = pd.DataFrame(results)
df_summary.to_csv('summary.csv', index=False)
print("✅ summary.csv 已生成")

# ---------- 绘图 ----------
plt.rcParams.update({'font.size': 12})
markers = {1800:'o', 3600:'s', 7200:'^'}
colors = {1800:'blue', 3600:'green', 7200:'red'}

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

metrics = [
    ('avg_duration', 'Average Travel Time (s)'),
    ('avg_waitingTime', 'Average Waiting Time (s)'),
    ('avg_timeLoss', 'Average Time Loss (s)')
]

for ax, (col, ylabel) in zip(axes, metrics):
    for dur in [1800, 3600, 7200]:
        subset = df_summary[df_summary['duration'] == dur]
        ax.plot(subset['interval'], subset[col],
                marker=markers[dur], color=colors[dur],
                label=f'{dur}s', linewidth=2)
    ax.set_xlabel('Departure Interval (s)')
    ax.set_ylabel(ylabel)
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.legend()

plt.tight_layout()
plt.savefig('summary_plots.png', dpi=200)
print("✅ summary_plots.png 已生成")

# 额外：单独绘制每张图（可选）
for col, title in metrics:
    plt.figure(figsize=(6,4))
    for dur in [1800, 3600, 7200]:
        subset = df_summary[df_summary['duration'] == dur]
        plt.plot(subset['interval'], subset[col],
                 marker=markers[dur], color=colors[dur],
                 label=f'{dur}s', linewidth=2)
    plt.xlabel('Departure Interval (s)')
    plt.ylabel(title)
    plt.title(title)
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f'{col}.png', dpi=200)
    print(f"✅ {col}.png 已生成")

print("\n🎉 全部完成！")
