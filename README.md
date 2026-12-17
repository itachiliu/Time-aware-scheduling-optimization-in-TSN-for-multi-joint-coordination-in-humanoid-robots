# JCWS 多关节协同时间感知调度

《面向人形机器人多关节协同的TSN时间感知调度优化方法》的仿真代码、实验数据与绘图脚本。

JCWS（Joint Coordination-aware Compact Window Scheduling）根据各关节反馈帧的最晚入队时刻，计算共享出口连续发送整组反馈的最早开门时刻和最短窗宽。模型使用等长反馈帧、单个非抢占式交换机出口和持续积压的视频队列。全部数据来自合成流量仿真，不含机器人实测数据。

<img src="figures/figure1.png" width="580" alt="JCWS 离线配置、交换机共享出口和两种门控时序">

## 快速开始

在项目根目录用 Python 3.10 或更高版本运行。Windows 可将 `python` 改为 `py`。前两条命令仅需 Python 标准库，无需硬件、网络连接或预装 OMNeT++。

```bash
python reproduce.py
python reproduce.py --full
```

- 快速验证会生成图 1 的 SVG 和门控列表，穷举 1,320 组小规模算例，并用已保存的事件记录对照 48,000 帧的完成时刻和视频计数。通过时显示 `PASS: 3 CSV files and Figure 1 verified`。
- 完整运行会重新计算 8 种调度方案、抖动实验、2,112 组可行性检验、关节规模及视频帧长实验，核对全部 16 个 CSV 文件。通过时显示 `PASS: 16 CSV files and Figure 1 verified`。
- 每次运行都在 `build/run-*` 下创建独立目录，保留仓库中的原始数据。基础命令复用已保存的 OMNeT++ 记录。`--inet` 选项会重新编译并运行事件模型。

## 论文基准工况

每周期 1 ms，12 个关节分两组，链路速率 1 Gbit/s，反馈帧 128 B，视频帧 1,500 B。两组在 0–4 μs 和 18–26 μs 内独立均匀入队，门控粒度 1 μs，出口截止时间 35 μs。随机种子为 42 至 51，每个种子运行 10,000 周期。

| 方案 | 按时到齐率 | 整组完成时刻 P99（μs） | 首末帧平均完成时间差（μs） | 每周期视频帧数 |
| --- | ---: | ---: | ---: | ---: |
| 严格优先级 | 63.691% | 40.269 | 24.684 | 81.068 |
| ATAS | 76.543% | 40.424 | 25.540 | 79.656 |
| 宽窗口 | 100% | 29.848 | 25.484 | 79 |
| 双窗口 | 100% | 33.104 | 27.920 | 80 |
| JCWS | 100% | 33.208 | 13.024 | 81 |

完整数据见[表 1](results/table1.csv)。首末帧时间差仅统计按时到齐的周期。JCWS 使用已知入队上界，ATAS 使用历史到达间隔进行在线预测。与宽窗口相比，JCWS 的反馈窗口从 34 μs 缩至 15 μs，整组完成时刻的 P99 推迟 3.360 μs。出口发送时间差不能直接代表关节采样或运动同步精度。

## 论文与代码对照

| 内容 | 实现 | 数据或图形 |
| --- | --- | --- |
| 算法 1 与小规模穷举 | [jcws.py](src/jcws.py)、[test_jcws.py](src/test_jcws.py) | [门控列表](results/jcws_gcl.csv) |
| 图 1 调度架构与时序 | [diagram.py](src/diagram.py) | [SVG](figures/figure1.svg)、[PNG](figures/figure1.png) |
| 图 2 最晚入队时刻、图 3 抖动影响 | [plots.py](src/plots.py) | [图 2](figures/figure2.png)、[图 3](figures/figure3.png) |
| 表 1 调度对照 | [study.py](src/study.py)、[atas.py](src/atas.py)、[extra.py](src/extra.py)、[oracle.py](src/oracle.py) | [基准结果](results/table1.csv)、[逐种子数据](results/runs.csv)、[ATAS 数据](results/atas_runs.csv) |
| 表 2 网格与表 3 关节规模 | [study.py](src/study.py)、[tables.py](src/tables.py) | [表 2](results/table2.csv)、[表 3](results/table3.csv) |
| 跨平台逐帧验证 | [OMNeT++ 与 INET 模型](inet/)、[回放数据](data/replay/) | [静态门控](results/inet/validation.csv)、[ATAS](results/inet/adaptive_check.csv) |

## 重新绘图与编译事件模型

重画图 2 和图 3 需安装 Matplotlib 和中文字体。图 1 的 SVG 由标准库生成，导出 PNG 需要 Inkscape。

```bash
python -m pip install -r requirements-plots.txt
python reproduce.py --full --plots
```

从源码重新运行 OMNeT++ 需要 Linux、OMNeT++ 6.2.0 和 INET 4.6.0。按[复现实验说明](docs/REPRODUCIBILITY.md)初始化编译环境，再在项目根目录运行以下命令。

```bash
python reproduce.py --full --inet
```

文档列出了数据字段、算法边界、ATAS 原文出处、随机种子及逐帧对照方法。复现包未包含第三方仿真软件、字体或编译产物。
