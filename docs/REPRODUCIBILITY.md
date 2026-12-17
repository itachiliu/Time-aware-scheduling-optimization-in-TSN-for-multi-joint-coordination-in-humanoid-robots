# 面向人形机器人多关节协同的TSN时间感知调度优化方法

仓库提供论文所用的单出口模型、统计表、图、同轨迹回放配置和逐帧记录。全部数据是仿真产生的。没有机器人实测数据，不需要接入网络设备。

## 先运行算法1

推荐先在项目根目录运行 `python reproduce.py --full`。下文所列单个脚本的命令均在程序输出的 `build/run-*` 工作目录中运行。该目录由入口脚本把 src、inet 和 data/replay 中的文件组合而成。也可以直接在项目根目录运行 `python src/test_jcws.py` 做算法自检。

    python jcws.py
    python test_jcws.py

第一条命令按正文第2.5节的12关节算例生成 jcws_gcl.csv，所有时间均为整数纳秒。输入为每个关节的最晚入队时刻列表、单帧占用时间、门控时间粒度、出口截止时间和周期。上界列表保留每个源的值，即使数值相同也不能去重。示例输入刻意交错两组关节，验证配置与源编号无关。若已按上界排序，可传入 presorted=True 跳过排序。

基准输出中，threshold 为 18896 ns，start 为 19000 ns，width 为 15000 ns。周期内 [0,19000) 与 [34000,1000000) 仅开视频门，[19000,34000) 仅开反馈门。CSV 以 1 表示开门，0 表示关门。周期边界两侧的视频窗口连续使用，实际发送需启用保护带或等效的整帧准入检查。此表为逻辑配置，具体交换机的队列映射、时钟配置和寄存器格式需按硬件确定。

- OK 表示连续发送可行，输出有效门控列表。
- DEADLINE_ONLY 表示连续发送无法保证，但允许窗内等待时可以按时到齐。12关节第二组上界为 27500 ns 时属于此类。允许等待时可使用 [earliest_close − width, earliest_close)。
- INFEASIBLE 表示放宽连续约束后仍不能保证按时到齐，例如第二组上界为 26000 ns 的16关节配置。
- 后两种状态的 gates 均为空，start 和 width 只是用于诊断的连续发送候选值。earliest_close 是允许等待时的最早网格关门时刻。

test_jcws.py 枚举1至3个关节、入队上界在0至4之间的所有非降序列，帧占用时间取1或2，门控粒度取1、2或3，截止时间取4至7，周期取12，单位均为纳秒。共 (5+15+35)×2×3×4=1320 组抽象算例，用于验证算法逻辑。程序在每组内独立穷举每个源从0到其上界的全部整数到达组合及允许的网格窗口，核对可行性、最早起点和最短宽度。它还核验了第2.5节的逻辑门表及第3节的两种不可行情形。

## 用普通电脑核对结果

在程序生成的工作目录中运行以下脚本。复现实验所用 Python 版本为 3.12.16。以下命令仅用标准库。Windows 下可将 python 换成 py。

    python study.py
    python extra.py
    python oracle.py
    python inet/check.py
    python inet/compare.py
    python tables.py

前三条命令分别运行原始对照、ATAS 配对实验和理想预知试验，会覆盖同名结果。第四、五条命令使用包内保存的 OMNeT++ 记录进行逐帧比对。最后一条汇总主表，并检查不同脚本使用同一条到达序列时结果一致。若修改模型或种子，应按下文重新运行 INET，再做一致性检查。需要保留原始数据时请重新运行根目录的 reproduce.py 生成独立工作目录。

图1的两幅子图由 diagram.py 根据基准配置和第2.5节参数生成。图1(b)仅画出周期开始后的前34 μs。斜线代表视频门开放，发送整帧需满足剩余开放时间约束。仓库的 figures 目录中已附三幅图的 PNG 和 SVG 文件。若需重绘图1，先运行 python jcws.py，再执行以下命令。第二条命令需安装 Inkscape，原稿使用思源宋体系列字体 Noto Serif CJK SC。

    python diagram.py
    inkscape figure1.svg --export-dpi=600 --export-filename=figure1.png

如要重画图2和图3的黑白曲线，请安装 Matplotlib 和宋体、思源宋体或其他可用的中文字体，然后运行以下命令。图的 PNG 适用于 Word，SVG 可用于编辑。

    python -m pip install matplotlib
    python plots.py

## 与论文对应的文件

- 数据及 INET 配置中的 Compact 与正文的 JCWS 对应。study.py 和 extra.py 均使用 jcws.py 返回的基准配置。压力测试保持此配置不变，表2和表3按各组输入重新配置。
- 表3对应 table3.csv，列出4至16个关节的连续发送候选窗口。16关节行的35944 ns是按网格起点17000 ns连续发送的候选完成时刻。正文的35472 ns是允许等待时由第二组最晚到达决定的下界。两者均超出35000 ns。


- 表1汇总在 table1.csv。原始对照在 baseline.csv 和 runs.csv 中，ATAS 在 atas_runs.csv 和 atas_compare.csv 中，理想预知诊断在 oracle.csv 中。success_pct 是按时到齐率，单位为百分数。success_sd 是10个随机种子间的样本标准差，单位为百分点。p99_us 是对各轮最近秩99分位数再取均值，未发完时记无穷大。span_ontime_us 仅统计按时完成的周期。video_frames 是饱和视频队列下每周期能发完的帧数。
- SP、Wide、Split、Early、Late、Compact 分别对应严格优先级、宽窗口、双窗口、前移、后移和本文方法。前移和后移是固定偏移对照，双窗口是一种分组预留配置。它们不代表任何已发表算法的完整实现。
- 图2使用与图1(b)相同的最晚到达序列。图3读取 atas_compare.csv，shared=0 表示第二组每帧独立抽样，shared=1 表示共用一个采样值。宽窗口和本文窗口关门时刻相同，且都能容纳12帧连续发送，故是否发完整组的判定相同。时间按整数纳秒模拟，图3横坐标为微秒。
- 表2读取 grid.csv。对各 h_ns 分组，分别把 no_idle_ok 和 deadline_only_ok 列求和，前者是后者的子集。数值 0 表示不满足相应约束，1 表示满足。程序按网格枚举起点并检查解析判据。scale.csv 是基准抖动下的关节数扫描。video.csv 给出视频帧长变化时三个窗口方案的容量。
- inet/validation.csv 记录3种静态窗口方案的反馈帧总数、最大时间差和视频计数。inet/arrivals.txt 每行是一个周期的12个有序到达时刻，单位为纳秒。inet/Wide.txt、Split.txt、Compact.txt 中各行分别为绝对完成时刻和本周期帧序号，末行是去掉预热周期后的视频帧总数。排除了第0个周期，每个配置各比较12 000帧。
- 所有配置使用1 Gbit/s链路，148 B和1 520 B等效占用长度已包括8 B前导码及帧起始定界符、12 B等效帧间隔。完成时刻包含末帧后间隔，不能直接与网卡收包时间戳相等同。超出设计到达上界的压力实验只在 Python 中进行，过期反馈不跨周期服务。

## 已发表算法的实现范围

对照依据为 Máté、Simon 和 Maliosz 在 Journal of Network and Systems Management 发表的 [Asynchronous Time-Aware Shaper for Time-Sensitive Networking](https://doi.org/10.1007/s10922-022-09688-y)，2022，30(4)，文章号 76。采用其第 3.1.1 节的负相关预测器和第 3.2 节带发送反馈的版本。每关节对应一个单帧周期流，不启用突发检测。此处复现算法在本稿模型中的行为，原论文网络和流量设置不在复现范围内。

- 对各关节分别保留上一到达时刻与平滑间隔。按原文式（4）预测，下一时刻为上次到达时刻加两倍更新后的平滑间隔。平滑系数取 0.3，初值采用前两次到达间隔。预测取整到纳秒。
- 按原文第 3.2.1 节记录逐流最大提前误差，保护带上限为 592 ns。视频门关闭区间为预测时刻减保护带至预测时刻加 1 184 ns，按左闭右开处理。多个流的区间取并集。高优先级始终可发，视频帧须在下一次关门前发完。反馈到达与发送完成后，根据原文算法3、4重新确定视频门。所有方案均不抢占已开始发送的帧。
- Python 实现只跳过允许连续发视频的空档，OMNeT++ 的 Adaptive.cc 对每次到达、发送和完成独立处理。ATAS 为在线算法，本文静态方案预先知道设计到达上界。ATAS 使用纳秒级预测，静态窗口仅按 1 μs 网格配置。二者使用相同测量序列、传输时长与截止时间，掌握的信息及门控更新方式不同。
- 以种子 10000 加当前种子的独立历史预热 ATAS 100 周期，之后再读取与静态方案相同的 10000 周期。每个抖动档单独预热。基准实验的 shared 为 0，jitter_us 为 8。completion_cdf.csv 给出不同观察时刻已发完的组所占百分比，未重设门控。stress.csv 保留原有更密的静态窗口压力测试。
- oracle.py 是无法在线获得的理想预知诊断，假设可以知道下一实际到达时刻，视频按空隙填充，反馈到达后只等待同队列反馈帧。它不属于文献的算法。该诊断说明，仅改善对未来的了解就能改变到齐率。
- inet/by_source.txt 包含 100 周期独立历史和种子 42 的前 1001 周期，按源编号保留到达时刻。与静态重放相同，丢弃种子 42 的第 0 周期，取第 1 至 1000 周期。inet/Adaptive.txt 给出相对统计起点的完成时刻和源编号，末行记录视频数。inet/adaptive_check.csv 保存单独的 ATAS 跨实现核对统计。主表均值与短片段计数的统计区间不同。

## 从源代码重新运行 INET

实跑环境为 Linux x86-64、OMNeT++ 6.2.0（命令行模式）、INET 4.6.0、G++。仅模拟出口排队与门控，不加载整机或完整以太网协议栈。仓库不分发第三方程序。使用 [OMNeT++](https://omnetpp.org/download/) 和 [INET](https://inet.omnetpp.org/Download.html) 对应版本，并按照各自说明安装编译依赖。进入已编译的 OMNeT++ 根目录，执行 source setenv，确认 opp_makemake、opp_featuretool、make 与 python3 可用。

在全新解压的 INET 4.6.0 源码根目录执行以下命令以构建实验所用队列模块。功能选择会改变该副本的构建选项，请勿在其他在用工程中直接切换。

    export INET_ROOT="$PWD"
    opp_featuretool disable all
    opp_featuretool enable Queueing Clock
    make MODE=release -j4

保持当前终端环境，切换至仓库根目录，执行以下命令。程序会在新建的工作目录中调用 inet/run.sh。

    python reproduce.py --full --inet

inet/run.sh 构建 TraceSource.cc 和 Adaptive.cc，按 omnetpp.ini 顺次运行3种静态配置并执行 check.py，再按 events.ini 运行独立的 OMNeT++ 事件模型，执行 compare.py。Bench.ned 中的 PacketQueue、PeriodicGate、PriorityScheduler、PacketServer 均由 INET 提供。视频通过 PassivePacketSource 持续供给，门采用隐式保护带，交换机只在剩余开放时间足以发送完整帧时取帧。静态配置总时长为1.001 s，ATAS 含额外预热共1.101 s。这里以空闲周期起点为参考，视频跨周期连续发送，统计窗口从1 ms到1 001 ms。

预期输出为 Wide、Compact、Split 的最大时间差均为0 ns，视频计数依次为79 000、81 000、80 000。ATAS 逐帧完成时刻最大差为 0 ns，视频计数为 79 662。该比较只检验两个实现的逻辑一致性，未检验合成流量是否符合特定机器人。
