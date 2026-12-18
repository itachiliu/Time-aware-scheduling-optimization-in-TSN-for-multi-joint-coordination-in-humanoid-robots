# JCWS 调度实验

《面向人形机器人多关节协同的TSN时间感知调度优化方法》的实验代码与结果。实验使用合成流量，模拟多个关节反馈与视频流共享一个交换机出口的场景。

## 复现实验

下载仓库并解压，在包含 `reproduce.py` 的目录打开终端。使用 Python 3.10 或更高版本，仅需标准库，无需机器人或 TSN 设备。Windows 下可将 `python` 换成 `py`。

```bash
python reproduce.py --full
```

程序先运行 JCWS 算例和小规模穷举测试，再复现表 1～3 及第 3.3 节的截止时间与裕量实验。看到 `PASS: tables 1-3` 和 `PASS: deadline and margin` 表示两项核对均通过。每次运行的输出保存在新的 `build/run-*` 目录中。若只需快速自检，运行 `python reproduce.py`。

| 论文结果 | 参考数据 |
| --- | --- |
| 表 1　12 关节基准工况下的调度结果 | [table1.csv](results/table1.csv) |
| 表 2　不同门控粒度下的可行配置数 | [table2.csv](results/table2.csv) |
| 表 3　关节数量与 JCWS 候选窗口 | [table3.csv](results/table3.csv) |

[JCWS 实现](src/jcws.py)与[仿真参数](src/study.py)位于 `src/`。代码中的 `Compact` 对应 JCWS。算法先最小化窗宽，再选最早关门时刻。所有可行配置均返回门控列表，`worst_idle` 记录从开门到末帧完成前的最大累计空闲时间（ns）。不可行时只给出诊断值。ATAS 对照采用 [Máté 等人的单帧周期流方法](https://doi.org/10.1007/s10922-022-09688-y)。实验条件与指标定义见论文第 3 节。

## 单独复现截止时间与裕量实验

完整运行已包含这两项实验。只需核对这部分时，运行以下命令。

```bash
python reproduce.py --deadline
```

[实验脚本](src/deadline.py)使用 10 个随机种子，每个种子运行 10 000 个周期，生成两个文件。

- `deadline.csv` 固定到达序列与调度策略，在 35～60 μs 范围内每隔 1 μs 统计严格优先级、ATAS、宽窗口和 JCWS 的按时到齐率。
- `margin.csv` 在第二组整批到达、入队区间宽度为 9 μs 时，对比上界裕量为 0 和 1 μs 的两种窗口配置。

## 可选的跨平台验证

在 Linux 下使用 OMNeT++ 6.2.0 和 INET 4.6.0。先在 OMNeT++ 根目录执行 `source setenv`，再将 `INET_ROOT` 设为已编译的 INET 根目录，确保已启用 Queueing 和 Clock 模块。回到项目根目录运行以下命令。

```bash
python3 reproduce.py --inet
```

程序生成输入序列，编译并运行 [inet/](inet/) 中的模型，核对基准工况下 4 种方案的反馈帧完成时刻和视频帧计数，并在 `Waiting` 配置下验证允许窗内等待的情形。看到 `PASS: cross-platform comparison` 表示核对通过。
