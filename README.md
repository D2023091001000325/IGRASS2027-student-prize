# IGARSS 2027 Student Prize — Sparse Crowdsourced ETA for Urban Traffic Field Reconstruction

本仓库为 **IGARSS 2027（IEEE International Geoscience and Remote Sensing Symposium）学生奖（Student Prize）** 申报材料，配套 EDAS 摘要与 SUMO 数字孪生仿真证据。

## 论文

**Sparse Crowdsourced ETA as Volunteered Geospatial Observations for Urban Traffic Field Reconstruction**

- 将商业地图路径级 ETA 形式化为对路段行程时间场的稀疏线性观测 `y = Hτ + ε`
- 三个物理先验：OpenStreetMap 自由流下界、图拉普拉斯平滑、从 ETA 自学习的道路等级延误修正
- 在南昌昌北大学城 SUMO 数字孪生（610 有向边、129.2 km、66 信号灯）上，200 个 OD 观测将边级 MAPE 从 25.4%（自由流基线）降至 20.3%，20% 相对误差内恢复的边比例（ERR20）达 63%；观测越稀疏，增益越明显

## 团队

| 角色 | 姓名 |
|---|---|
| 指导教师 | 黄晓辉（Xiaohui Huang） |
| 队员 | 丁凡钧（Fanjun Ding）、姜畅（Jiang Chang）、黄雨佳（Huang Yujia）、邹云豪（Zou Yunhao）、洪瑞铧（Hong Ruihua） |

单位：华东交通大学（East China Jiaotong University），南昌

## 提交渠道

| 渠道 | 链接 |
|---|---|
| EDAS 投稿系统 | <https://edas.info> |
| IGARSS 2027 Call for Papers | <https://2027.ieeeigarss.org/call_for_papers.php> |

摘要已完成并通过 EDAS 提交（`igarss2027/abstract_only.pdf`，作者 Fanjun Ding and Xiaohui Huang）。

## 目录结构

```
igarss2027/                  IGARSS 2027 论文材料
  abstract.tex                 摘要 LaTeX 源码（IEEEtran，单页摘要，含 Figure 1）
  abstract_only.pdf            EDAS 提交的摘要版（2 页）
  full_paper.pdf               全文草稿（3 页；二、三作者名额见团队名单：姜畅、黄雨佳、邹云豪、洪瑞铧）
  IGARSS2027.pdf               单页摘要 PDF（EDAS 提交版排版）
  source.docx                  论文 Word 源文件
  IGARSS2027.sty               会议 LaTeX 样式
  call_for_papers.pdf          征文要求（官方 CFP 存档）
  code/
    fig1_reconstruction_accuracy.py   图 1 重构精度生成脚本
    fig1_reconstruction_accuracy.png / .pdf

simulation-challenge/        全国大学生仿真建模应用挑战赛同源成果
  BSCF2604406.pdf             论文《基于高德GIS数据的昌北大学城交通数字孪生建模与治理仿真》（56 页，队号 BSCF2604406）
  B-SCF2604406-fz.mp4         仿真演示视频

sumo/                        SUMO 交通仿真实验数据与代码
  cfg/                        仿真配置（nc_changbei.sumocfg 等）
  data/
    net/                      路网文件（.net.xml）
    rou/                      路线文件（不同时长、渗透率组合，85 个）
    raw/                      原始数据
  result/                     202610–202611 批次结果（tripinfo、汇总图表等）
  result_20261031/            2026-10-31 批次：15 组实验（dur600/1800 × p025–p300）
  pythonfile/
    analyze/                  自动化实验脚本（12/15 组批量运行）
    summarize/                结果汇总脚本
  routes.rou.xml / trips.trips.xml
  txt/                        SUMO 运行日志
  2026-10-30-22-47-30/        OSM 取数快照（osm_bbox）
```

## 复现要点

1. 安装 [SUMO](https://sumo.dlr.de)（实验使用 1.28.0）。
2. 路网与路线见 `sumo/data/`，仿真配置见 `sumo/cfg/` 与 `sumo/result_20261031/`（每组附 `.sumocfg`）。
3. 批量实验：`python sumo/pythonfile/analyze/auto_run_15_experiments_20261104205520.py`；汇总：`python sumo/pythonfile/summarize/summarize.py`。
4. 重构精度图：`python igarss2027/code/fig1_reconstruction_accuracy.py`。

## 说明

- 高德（AMap）ETA 与路线估时数据为接口获取的聚合结果，本仓库仅存仿真与统计研究所需文件。
- `full_paper.pdf` 为草稿快照，正式作者排序以 EDAS 提交记录为准。

## License

见 [LICENSE](LICENSE)。

> AI生成
