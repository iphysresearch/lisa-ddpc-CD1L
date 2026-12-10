#!/usr/bin/env python3
"""
LISA L1 数据分析脚本
用于分析 LISA 任务的 Level-1 (L1) 引力波数据
文件: mojito_light_731d_0.25s_L1_0_0_20251218T000909441368Z.h5

作者: Claude Code
日期: 2026-12-10
"""

import h5py
import numpy as np
import matplotlib.pyplot as plt
from scipy import signal
from typing import Dict, List, Tuple, Optional
import sys
import os


class LISADataAnalyzer:
    """LISA L1 数据分析器"""

    def __init__(self, filepath: str):
        """
        初始化分析器

        Parameters:
        -----------
        filepath : str
            HDF5 数据文件路径
        """
        self.filepath = filepath
        self.file = None
        self.metadata = {}

    def __enter__(self):
        """上下文管理器入口"""
        self.file = h5py.File(self.filepath, 'r')
        self._load_metadata()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器退出"""
        if self.file:
            self.file.close()

    def _load_metadata(self):
        """加载文件元数据"""
        self.metadata = {
            'laser_frequency': self.file.attrs.get('laser_frequency'),
            'lolipops_version': self.file.attrs.get('lolipops_version'),
            'modulation_frequencies': self.file.attrs.get('modulation_frequencies'),
            'pipeline_name': self.file.attrs.get('pipeline_name'),
        }

        # TDI采样信息
        tdi_sampling = self.file['tdis']['sampling'].attrs
        self.metadata['tdi_sampling'] = {
            'fs': tdi_sampling['fs'],
            'dt': tdi_sampling['dt'],
            'size': tdi_sampling['size'],
            'duration': tdi_sampling['duration'],
            't0': tdi_sampling['t0'],
        }

    def print_summary(self):
        """打印数据集概要信息"""
        print("=" * 80)
        print("LISA L1 数据集概要")
        print("=" * 80)
        print(f"\n文件: {os.path.basename(self.filepath)}")
        print(f"大小: {os.path.getsize(self.filepath) / 1e9:.2f} GB")
        print(f"\n生成管道: {self.metadata['pipeline_name']}")
        print(f"Lolipops版本: {self.metadata['lolipops_version']}")
        print(f"激光频率: {self.metadata['laser_frequency']:.3e} Hz")
        print(f"调制频率: {self.metadata['modulation_frequencies']} Hz")

        print("\n数据采样:")
        tdi_samp = self.metadata['tdi_sampling']
        print(f"  采样率: {tdi_samp['fs']} Hz")
        print(f"  采样间隔: {tdi_samp['dt']} s")
        print(f"  总数据点: {tdi_samp['size']:,}")
        print(f"  持续时间: {tdi_samp['duration']/86400:.2f} 天 ({tdi_samp['duration']/86400/365.25:.4f} 年)")
        print(f"  起始时间 (GPS): {tdi_samp['t0']} s")

        print("\n顶层数据组:")
        for key in self.file.keys():
            print(f"  - {key}")

    def get_tdi_channels(self) -> List[str]:
        """获取所有TDI通道名称"""
        return ['X2', 'Y2', 'Z2', 'A2', 'E2', 'T2']

    def get_eta_channels(self) -> List[str]:
        """获取所有eta通道名称"""
        return ['eta_12', 'eta_13', 'eta_21', 'eta_23', 'eta_31', 'eta_32']

    def read_tdi_data(self, channel: str, start_idx: int = 0,
                      length: Optional[int] = None) -> np.ndarray:
        """
        读取TDI通道数据

        Parameters:
        -----------
        channel : str
            通道名称 ('X2', 'Y2', 'Z2', 'A2', 'E2', 'T2')
        start_idx : int
            起始索引
        length : int, optional
            读取长度，None则读取全部

        Returns:
        --------
        np.ndarray
            TDI数据
        """
        if length is None:
            return self.file['tdis'][channel][start_idx:]
        else:
            return self.file['tdis'][channel][start_idx:start_idx+length]

    def read_eta_data(self, channel: str, start_idx: int = 0,
                      length: Optional[int] = None) -> np.ndarray:
        """
        读取eta通道数据

        Parameters:
        -----------
        channel : str
            通道名称 ('eta_12', 'eta_13', 'eta_21', 'eta_23', 'eta_31', 'eta_32')
        start_idx : int
            起始索引
        length : int, optional
            读取长度

        Returns:
        --------
        np.ndarray
            eta数据
        """
        if length is None:
            return self.file['tdis'][channel][start_idx:]
        else:
            return self.file['tdis'][channel][start_idx:start_idx+length]

    def compute_statistics(self, channel: str, sample_size: int = 10000000) -> Dict:
        """
        计算通道统计信息

        Parameters:
        -----------
        channel : str
            通道名称
        sample_size : int
            用于统计的样本大小

        Returns:
        --------
        dict
            统计信息字典
        """
        data = self.read_tdi_data(channel, 0, sample_size)

        return {
            'mean': np.mean(data),
            'std': np.std(data),
            'min': np.min(data),
            'max': np.max(data),
            'median': np.median(data),
            'rms': np.sqrt(np.mean(data**2))
        }

    def compute_psd(self, channel: str, segment_length: int = 4*3600,
                    start_idx: int = 0) -> Tuple[np.ndarray, np.ndarray]:
        """
        计算功率谱密度 (PSD)

        Parameters:
        -----------
        channel : str
            通道名称
        segment_length : int
            分段长度（采样点数），默认1小时
        start_idx : int
            起始索引

        Returns:
        --------
        freqs : np.ndarray
            频率数组
        psd : np.ndarray
            功率谱密度
        """
        fs = self.metadata['tdi_sampling']['fs']
        data = self.read_tdi_data(channel, start_idx, segment_length)

        # 使用Welch方法计算PSD
        freqs, psd = signal.welch(data, fs=fs, nperseg=min(len(data)//4, 4096))

        return freqs, psd

    def get_noise_estimates(self, channel_type: str = 'AET') -> np.ndarray:
        """
        获取噪声估计

        Parameters:
        -----------
        channel_type : str
            'AET', 'XYZ', 或 'eta'

        Returns:
        --------
        np.ndarray
            噪声协方差矩阵
        """
        return self.file['noise_estimates'][channel_type][:]

    def get_frequency_grid(self) -> np.ndarray:
        """
        获取噪声估计的频率网格

        Returns:
        --------
        np.ndarray
            对数间隔的频率数组
        """
        freq_attrs = self.file['noise_estimates']['log_frequency_sampling'].attrs
        fmin = freq_attrs['fmin']
        fmax = freq_attrs['fmax']
        size = freq_attrs['size']

        return np.logspace(np.log10(fmin), np.log10(fmax), size)

    def get_orbit_data(self, spacecraft: int) -> Dict[str, np.ndarray]:
        """
        获取航天器轨道数据

        Parameters:
        -----------
        spacecraft : int
            航天器编号 (1, 2, 或 3)

        Returns:
        --------
        dict
            包含'position'和'velocity'的字典
        """
        return {
            'position': self.file['orbits'][f'sc_position_{spacecraft}'][:],
            'velocity': self.file['orbits'][f'sc_velocity_{spacecraft}'][:]
        }

    def get_ltt_data(self, link: str) -> Tuple[np.ndarray, np.ndarray]:
        """
        获取光传播时间(LTT)数据

        Parameters:
        -----------
        link : str
            链路标识 ('12', '13', '21', '23', '31', '32')

        Returns:
        --------
        ltt : np.ndarray
            光传播时间
        ltt_derivative : np.ndarray
            光传播时间导数
        """
        ltt = self.file['ltts'][f'ltt_{link}'][:]
        ltt_deriv = self.file['ltts'][f'ltt_derivative_{link}'][:]
        return ltt, ltt_deriv

    def get_ttl_coefficients(self, link: str, signal_type: str = 'eta',
                             direction: str = 'rx') -> np.ndarray:
        """
        获取TTL系数

        Parameters:
        -----------
        link : str
            链路标识 ('12', '13', '21', '23', '31', '32')
        signal_type : str
            信号类型 ('eta' 或 'phi')
        direction : str
            方向 ('rx' 接收或 'tx' 发送)

        Returns:
        --------
        np.ndarray
            TTL系数
        """
        key = f'c_{link}_{signal_type}_{direction}'
        return self.file['ttl']['ttl_coefficients'][key][:]

    def analyze_data_quality(self) -> Dict:
        """
        分析数据质量标志

        Returns:
        --------
        dict
            数据质量报告
        """
        tdi_flags = self.file['tdis']['tdi_flags'][:]
        eta_flags = self.file['tdis']['eta_flags'][:]

        tdi_unique, tdi_counts = np.unique(tdi_flags, return_counts=True)
        eta_unique, eta_counts = np.unique(eta_flags, return_counts=True)

        return {
            'tdi_flags': {
                'unique_values': tdi_unique,
                'counts': tdi_counts,
                'percentages': tdi_counts / len(tdi_flags) * 100
            },
            'eta_flags': {
                'unique_values': eta_unique,
                'counts': eta_counts,
                'percentages': eta_counts / len(eta_flags) * 100
            }
        }

    def plot_time_series(self, channel: str, start_time: float = 0,
                        duration: float = 3600, save_path: Optional[str] = None):
        """
        绘制时间序列

        Parameters:
        -----------
        channel : str
            通道名称
        start_time : float
            起始时间（秒）
        duration : float
            持续时间（秒）
        save_path : str, optional
            保存路径
        """
        fs = self.metadata['tdi_sampling']['fs']
        start_idx = int(start_time * fs)
        length = int(duration * fs)

        data = self.read_tdi_data(channel, start_idx, length)
        time = np.arange(len(data)) / fs + start_time

        plt.figure(figsize=(12, 6))
        plt.plot(time, data, linewidth=0.5)
        plt.xlabel('Time (s)')
        plt.ylabel('Amplitude')
        plt.title(f'TDI Channel {channel} Time Series')
        plt.grid(True, alpha=0.3)

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图像已保存至: {save_path}")
        else:
            plt.show()
        plt.close()

    def plot_psd(self, channels: List[str], segment_length: int = 4*3600,
                save_path: Optional[str] = None):
        """
        绘制功率谱密度

        Parameters:
        -----------
        channels : list
            通道列表
        segment_length : int
            分段长度
        save_path : str, optional
            保存路径
        """
        plt.figure(figsize=(12, 8))

        for channel in channels:
            freqs, psd = self.compute_psd(channel, segment_length)
            plt.loglog(freqs, np.sqrt(psd), label=channel, alpha=0.8)

        plt.xlabel('Frequency (Hz)')
        plt.ylabel('Amplitude Spectral Density (1/√Hz)')
        plt.title('TDI Channel Power Spectral Density')
        plt.legend()
        plt.grid(True, alpha=0.3, which='both')

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图像已保存至: {save_path}")
        else:
            plt.show()
        plt.close()

    def plot_orbits(self, save_path: Optional[str] = None):
        """
        绘制航天器轨道

        Parameters:
        -----------
        save_path : str, optional
            保存路径
        """
        fig = plt.figure(figsize=(14, 10))

        # 3D orbit plot
        ax1 = fig.add_subplot(221, projection='3d')
        for sc in [1, 2, 3]:
            orbit = self.get_orbit_data(sc)
            pos = orbit['position']
            ax1.plot(pos[:, 0]/1e11, pos[:, 1]/1e11, pos[:, 2]/1e11,
                    label=f'SC{sc}', alpha=0.7)
        ax1.set_xlabel('X (10^11 m)')
        ax1.set_ylabel('Y (10^11 m)')
        ax1.set_zlabel('Z (10^11 m)')
        ax1.set_title('3D Orbit')
        ax1.legend()

        # XY plane projection
        ax2 = fig.add_subplot(222)
        for sc in [1, 2, 3]:
            orbit = self.get_orbit_data(sc)
            pos = orbit['position']
            ax2.plot(pos[:, 0]/1e11, pos[:, 1]/1e11, label=f'SC{sc}', alpha=0.7)
        ax2.set_xlabel('X (10^11 m)')
        ax2.set_ylabel('Y (10^11 m)')
        ax2.set_title('XY Plane Projection')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.axis('equal')

        # XZ plane projection
        ax3 = fig.add_subplot(223)
        for sc in [1, 2, 3]:
            orbit = self.get_orbit_data(sc)
            pos = orbit['position']
            ax3.plot(pos[:, 0]/1e11, pos[:, 2]/1e11, label=f'SC{sc}', alpha=0.7)
        ax3.set_xlabel('X (10^11 m)')
        ax3.set_ylabel('Z (10^11 m)')
        ax3.set_title('XZ Plane Projection')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        ax3.axis('equal')

        # YZ plane projection
        ax4 = fig.add_subplot(224)
        for sc in [1, 2, 3]:
            orbit = self.get_orbit_data(sc)
            pos = orbit['position']
            ax4.plot(pos[:, 1]/1e11, pos[:, 2]/1e11, label=f'SC{sc}', alpha=0.7)
        ax4.set_xlabel('Y (10^11 m)')
        ax4.set_ylabel('Z (10^11 m)')
        ax4.set_title('YZ Plane Projection')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        ax4.axis('equal')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"图像已保存至: {save_path}")
        else:
            plt.show()
        plt.close()


def main():
    """主函数：演示如何使用分析器"""

    # 数据文件路径
    data_file = 'mojito_light_731d_0.25s_L1_0_0_20251218T000909441368Z.h5'

    if not os.path.exists(data_file):
        print(f"错误: 找不到数据文件 {data_file}")
        return

    print("正在加载 LISA L1 数据...")

    with LISADataAnalyzer(data_file) as analyzer:
        # 打印概要
        analyzer.print_summary()

        # 分析数据质量
        print("\n" + "=" * 80)
        print("数据质量分析")
        print("=" * 80)
        quality = analyzer.analyze_data_quality()
        print("\nTDI标志:")
        for val, count, pct in zip(quality['tdi_flags']['unique_values'],
                                   quality['tdi_flags']['counts'],
                                   quality['tdi_flags']['percentages']):
            print(f"  值 {val}: {count:,} ({pct:.4f}%)")

        print("\neta标志:")
        for val, count, pct in zip(quality['eta_flags']['unique_values'],
                                   quality['eta_flags']['counts'],
                                   quality['eta_flags']['percentages']):
            print(f"  值 {val}: {count:,} ({pct:.4f}%)")

        # 计算各通道统计信息
        print("\n" + "=" * 80)
        print("TDI通道统计")
        print("=" * 80)
        for channel in analyzer.get_tdi_channels():
            stats = analyzer.compute_statistics(channel)
            print(f"\n{channel}:")
            print(f"  均值: {stats['mean']:.6e}")
            print(f"  标准差: {stats['std']:.6e}")
            print(f"  RMS: {stats['rms']:.6e}")
            print(f"  范围: [{stats['min']:.6e}, {stats['max']:.6e}]")

        # 轨道统计
        print("\n" + "=" * 80)
        print("轨道统计")
        print("=" * 80)
        for sc in [1, 2, 3]:
            orbit = analyzer.get_orbit_data(sc)
            pos = orbit['position']
            vel = orbit['velocity']
            pos_mag = np.linalg.norm(pos, axis=1)
            vel_mag = np.linalg.norm(vel, axis=1)

            print(f"\n航天器 {sc}:")
            print(f"  平均距离: {np.mean(pos_mag):.6e} m ({np.mean(pos_mag)/1.496e11:.6f} AU)")
            print(f"  平均速度: {np.mean(vel_mag):.6e} m/s")

        # 生成可视化（如果有matplotlib）
        try:
            print("\n" + "=" * 80)
            print("生成可视化图像")
            print("=" * 80)

            # 时间序列图
            print("\n生成时间序列图...")
            analyzer.plot_time_series('X2', start_time=0, duration=3600,
                                     save_path='tdi_timeseries_X2.png')

            # PSD图
            print("生成功率谱密度图...")
            analyzer.plot_psd(['X2', 'Y2', 'Z2'], save_path='tdi_psd.png')

            # 轨道图
            print("生成轨道图...")
            analyzer.plot_orbits(save_path='orbits.png')

        except Exception as e:
            print(f"可视化生成失败: {e}")

        print("\n" + "=" * 80)
        print("分析完成")
        print("=" * 80)


if __name__ == '__main__':
    main()
