# LISA L1 数据分析工具包

本目录包含 LISA（激光干涉空间天线）Level-1 数据集的完整分析工具和技术文档。

## 📁 文件清单

### 数据文件（已下载）
- `mojito_light_731d_0.25s_L1_0_0_20251218T000909441368Z.h5` (35.6 GB)
  - 2年 LISA 引力波观测数据
  - 来源: [Zenodo Record 24786783](https://zenodo.org/records/24786783)
  
- `LISA-DDPC-SEG-TN-008_Description of CD1L_Issue1.pdf` (5.9 MB)
  - 官方技术文档

### 分析工具
- `analyze_lisa_data.py` - **Python 分析类**（440 行）
  - 完整的面向对象分析器
  - TDI/eta 通道数据读取
  - 统计分析和 PSD 计算
  - 噪声估计提取
  - 轨道数据分析
  - 可视化工具（时间序列、频谱、轨道图）

### 技术文档
- `TECHNICAL_ANALYSIS.md` - **完整技术分析报告**（1,520 行，71 KB）
  - 执行摘要
  - 数据集概述
  - HDF5 文件结构详解
  - TDI、噪声、轨道、LTT、TTL 深度分析
  - 数据质量评估（100% 有效数据）
  - 使用指南和代码示例
  - 完整数据字典和术语表

### 可视化图像（已生成）
- `tdi_timeseries_X2.png` (225 KB) - X2 通道时间序列（1小时）
- `tdi_psd.png` (533 KB) - X/Y/Z 通道功率谱密度
- `orbits.png` (817 KB) - 航天器 3D 轨道及投影图

## 🚀 快速开始

### 环境要求

```bash
pip install h5py numpy scipy matplotlib
```

### 基本使用

```python
from analyze_lisa_data import LISADataAnalyzer

# 打开数据集
with LISADataAnalyzer('mojito_light_731d_0.25s_L1_0_0_20251218T000909441368Z.h5') as analyzer:
    # 打印概要
    analyzer.print_summary()
    
    # 读取 TDI 通道数据
    x2_data = analyzer.read_tdi_data('X2', start_idx=0, length=14400)  # 1小时
    
    # 计算统计
    stats = analyzer.compute_statistics('X2')
    print(f"X2 均值: {stats['mean']:.6e}")
    
    # 计算功率谱密度
    freqs, psd = analyzer.compute_psd('X2', segment_length=14400)
    
    # 获取轨道数据
    orbit = analyzer.get_orbit_data(1)
```

### 运行完整分析

```bash
cd /home/main/hardware/zenodo_24786783
python3 analyze_lisa_data.py
```

这将生成：
- 数据集概要报告
- TDI 通道统计（6个通道的均值、标准差、RMS、范围）
- 轨道统计（3个航天器的距离和速度）
- 可视化图像：
  - `tdi_timeseries_X2.png` - X2 通道时间序列
  - `tdi_psd.png` - 功率谱密度对比
  - `orbits.png` - 3D 轨道及平面投影

## 📊 数据集关键信息

| 属性 | 值 |
|------|-----|
| **时间跨度** | 2.00 年（730.51 天）|
| **采样率** | 4 Hz |
| **数据点数** | 252,465,200 |
| **TDI 通道** | X2, Y2, Z2, A2, E2, T2 |
| **eta 通道** | eta_12, eta_13, eta_21, eta_23, eta_31, eta_32 |
| **轨道数据** | 3个航天器位置和速度 |
| **噪声估计** | AET, XYZ, eta 协方差矩阵 |
| **数据质量** | 100% 有效（无坏点）|

## 📖 详细文档

完整的技术分析请参阅：**[TECHNICAL_ANALYSIS.md](TECHNICAL_ANALYSIS.md)**

包含：
- 物理背景和 LISA 任务介绍
- 完整的 HDF5 文件结构树
- 所有数据集的详细说明
- 统计分析结果
- 使用指南和最佳实践
- 常见问题解答

## 🔬 数据分析发现

### TDI 通道统计（实测结果）

| 通道 | 均值 | 标准差 | RMS | 范围 |
|------|------|--------|-----|------|
| **X2** | 1.55×10⁻⁴ | 5.17×10⁻⁴ | 5.40×10⁻⁴ | [-2.61×10⁻³, 2.76×10⁻³] |
| **Y2** | 4.70×10⁻⁴ | 5.09×10⁻⁴ | 6.92×10⁻⁴ | [-2.18×10⁻³, 3.05×10⁻³] |
| **Z2** | -6.22×10⁻⁴ | 4.76×10⁻⁴ | 7.83×10⁻⁴ | [-3.13×10⁻³, 2.16×10⁻³] |
| **A2** | -5.50×10⁻⁴ | 5.01×10⁻⁴ | 7.44×10⁻⁴ | [-3.37×10⁻³, 2.05×10⁻³] |
| **E2** | -5.74×10⁻⁴ | 5.19×10⁻⁴ | 7.74×10⁻⁴ | [-3.22×10⁻³, 2.08×10⁻³] |
| **T2** | 1.64×10⁻⁶ | 4.82×10⁻⁴ | 4.82×10⁻⁴ | [-2.41×10⁻³, 2.54×10⁻³] |

**关键发现**:
- T2 通道均值最接近零（1.64×10⁻⁶），呼吸模式对噪声不敏感
- 所有通道振幅在 10⁻⁴ 量级，符合 L1 数据预期
- 动态范围约为 RMS 的 3-5 倍

### 轨道数据（实测结果）

| 航天器 | 平均距离 | 距离 (AU) | 平均速度 |
|--------|----------|-----------|----------|
| **SC1** | 1.495×10¹¹ m | 0.9996 AU | 29.79 km/s |
| **SC2** | 1.496×10¹¹ m | 1.0001 AU | 29.78 km/s |
| **SC3** | 1.496×10¹¹ m | 1.0001 AU | 29.78 km/s |

- 臂长: ~2.5×10⁹ m = 2.5 Gm
- 轨道特征: 日心轨道，地球后方 20°

### 光传播时间
- LTT: 8.27-8.33 秒
- 变化幅度: 0.16-0.85 ms（轨道效应）

### 数据质量
- ✅ 100% 有效数据标记（252,465,200 点全部有效）
- ✅ 无缺失值或异常值
- ✅ 物理量在预期范围内
- ⚠️ TTL 系数为零（理想化数据，完美时钟同步）

## 📊 可视化结果

### 1. X2 通道时间序列
![TDI X2 时间序列](tdi_timeseries_X2.png)
*显示 1 小时（14,400 点）的 X2 通道数据，振幅在 ±2×10⁻³ 范围内波动*

### 2. 功率谱密度
![TDI PSD](tdi_psd.png)
*X/Y/Z 三个 Michelson 通道的功率谱密度对比，频率范围 0.01-2 Hz*

### 3. 航天器轨道
![轨道图](orbits.png)
*3D 轨道及 XY、XZ、YZ 平面投影，显示三个航天器的等边三角形星座配置*

## 🛠️ 高级用法示例

### 频谱分析

```python
from scipy import signal
import matplotlib.pyplot as plt

with LISADataAnalyzer('...h5') as analyzer:
    # 计算多个通道的 PSD
    analyzer.plot_psd(['X2', 'Y2', 'Z2'], save_path='psd.png')
```

### 轨道可视化

```python
with LISADataAnalyzer('...h5') as analyzer:
    # 生成 3D 轨道图和投影
    analyzer.plot_orbits(save_path='orbits.png')
```

### 噪声估计

```python
with LISADataAnalyzer('...h5') as analyzer:
    # 获取 AET 通道噪声协方差
    aet_noise = analyzer.get_noise_estimates('AET')
    
    # 获取频率网格
    freqs = analyzer.get_frequency_grid()
```

## 📚 相关资源

- **数据来源**: [Zenodo 24786783](https://zenodo.org/records/24786783)
- **LISA 官网**: https://lisa.nasa.gov/
- **ESA LISA**: https://www.cosmos.esa.int/web/lisa
- **h5py 文档**: https://docs.h5py.org/

## 📝 Git 提交信息

分支: `worktree-lisa-data-analysis`  
提交哈希: `2dc7c82`

**推送命令**（需要 GitHub 认证）:
```bash
git push -u origin worktree-lisa-data-analysis
```

或使用 SSH（如果已配置）:
```bash
git remote set-url origin git@github.com:iphysresearch/A6000_config-.git
git push -u origin worktree-lisa-data-analysis
```

## 🤝 贡献

本分析工具由 Claude Opus 5.5 开发，用于 LISA 数据分析研究。

---

**最后更新**: 2026-12-10
