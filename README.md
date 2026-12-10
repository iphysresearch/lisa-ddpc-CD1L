# LISA L1 Data Analysis Toolkit

Complete analysis toolkit for LISA (Laser Interferometer Space Antenna) Level-1 gravitational wave dataset.

**中文版本**: [README_zh.md](README_zh.md)

---

## 📋 Overview

This repository provides comprehensive tools and documentation for analyzing LISA DDPC CD1L dataset from [Zenodo Record 24786783](https://zenodo.org/records/24786783).

**Dataset**: `mojito_light_731d_0.25s_L1_0_0_20251218T000909441368Z.h5` (35.6 GB)
- **Duration**: 2 years (730.51 days)
- **Sampling rate**: 4 Hz
- **Data points**: 252,465,200
- **Data quality**: 100% valid (no bad samples)

---

## 🚀 Quick Start

### Requirements

```bash
pip install h5py numpy scipy matplotlib
```

### Basic Usage

```python
from analyze_lisa_data import LISADataAnalyzer

# Open dataset
with LISADataAnalyzer('mojito_light_731d_0.25s_L1_0_0_20251218T000909441368Z.h5') as analyzer:
    # Print summary
    analyzer.print_summary()
    
    # Read TDI channel data (1 hour)
    x2_data = analyzer.read_tdi_data('X2', start_idx=0, length=14400)
    
    # Compute statistics
    stats = analyzer.compute_statistics('X2')
    print(f"X2 mean: {stats['mean']:.6e}")
    
    # Compute PSD
    freqs, psd = analyzer.compute_psd('X2', segment_length=14400)
    
    # Get orbit data
    orbit = analyzer.get_orbit_data(1)
```

### Run Complete Analysis

```bash
python3 analyze_lisa_data.py
```

Generates:
- Dataset summary report
- TDI channel statistics (6 channels)
- Spacecraft orbit statistics (3 spacecraft)
- Visualizations: time series, PSD, orbit plots

---

## 📊 Key Results

### TDI Channel Statistics (Measured, 10M point sample)

| Channel | Mean | Std Dev | RMS | Range |
|---------|------|---------|-----|-------|
| **X2** | 1.55×10⁻⁴ | 5.17×10⁻⁴ | 5.40×10⁻⁴ | [-2.61×10⁻³, 2.76×10⁻³] |
| **Y2** | 4.70×10⁻⁴ | 5.09×10⁻⁴ | 6.92×10⁻⁴ | [-2.18×10⁻³, 3.05×10⁻³] |
| **Z2** | -6.22×10⁻⁴ | 4.76×10⁻⁴ | 7.83×10⁻⁴ | [-3.13×10⁻³, 2.16×10⁻³] |
| **A2** | -5.50×10⁻⁴ | 5.01×10⁻⁴ | 7.44×10⁻⁴ | [-3.37×10⁻³, 2.05×10⁻³] |
| **E2** | -5.74×10⁻⁴ | 5.19×10⁻⁴ | 7.74×10⁻⁴ | [-3.22×10⁻³, 2.08×10⁻³] |
| **T2** | 1.64×10⁻⁶ | 4.82×10⁻⁴ | 4.82×10⁻⁴ | [-2.41×10⁻³, 2.54×10⁻³] |

**Key Observations**:
- T2 channel has the smallest mean (1.64×10⁻⁶) - breathing mode characteristic
- All channels have amplitudes at ~10⁻⁴ order of magnitude
- Dynamic range is ~3-5× RMS

### Spacecraft Orbits (Measured)

| Spacecraft | Mean Distance | Distance (AU) | Mean Velocity |
|------------|---------------|---------------|---------------|
| **SC1** | 1.495×10¹¹ m | 0.9996 AU | 29.79 km/s |
| **SC2** | 1.496×10¹¹ m | 1.0001 AU | 29.78 km/s |
| **SC3** | 1.496×10¹¹ m | 1.0001 AU | 29.78 km/s |

- **Arm length**: ~2.5 Gm (2.5×10⁹ m)
- **Light travel time**: 8.27-8.33 seconds
- **Orbit type**: Heliocentric, trailing Earth by ~20°

### Data Quality

| Check | Status | Note |
|-------|--------|------|
| Total points | 252,465,200 | ✅ |
| Valid data | 100% | ✅ |
| Bad flags | 0 | ✅ |
| NaN/Inf | 0 | ✅ |
| Time continuity | No gaps | ✅ |
| TTL coefficients | All zero | ⚠️ Idealized |

**Overall Grade**: **A+ (Excellent)**

---

## 📈 Visualizations

### 1. X2 Channel Time Series
![TDI X2 Time Series](tdi_timeseries_X2.png)
*1-hour (14,400 points) X2 channel data, amplitude range ±2×10⁻³*

### 2. Power Spectral Density
![TDI PSD](tdi_psd.png)
*PSD comparison for X/Y/Z Michelson channels, frequency range 0.01-2 Hz*

### 3. Spacecraft Orbits
![Orbits](orbits.png)
*3D orbits with XY, XZ, YZ plane projections showing equilateral triangle constellation*

---

## 📖 Documentation

### Main Documentation
- **[TECHNICAL_ANALYSIS.md](TECHNICAL_ANALYSIS_zh.md)** (Chinese) - Complete technical analysis (1,520+ lines)
  - Executive summary
  - Dataset overview
  - HDF5 structure breakdown
  - In-depth TDI, noise, orbit, LTT, TTL analysis
  - Data quality assessment
  - Usage guide with code examples

### Additional Files
- **[PROJECT_COMPLETION_REPORT.md](PROJECT_COMPLETION_REPORT_zh.md)** (Chinese) - Project summary
- **analyze_lisa_data.py** (440 lines) - Full-featured Python analyzer

---

## 🛠️ Advanced Usage

### Custom Time Series Plot

```python
with LISADataAnalyzer('...h5') as analyzer:
    # Plot 2 hours starting from t=1000s
    analyzer.plot_time_series('Y2', start_time=1000, duration=7200, 
                             save_path='custom_timeseries.png')
```

### Custom PSD (All 6 Channels)

```python
with LISADataAnalyzer('...h5') as analyzer:
    analyzer.plot_psd(['X2', 'Y2', 'Z2', 'A2', 'E2', 'T2'], 
                     segment_length=28800,  # 2 hours
                     save_path='custom_psd_all.png')
```

### Noise Estimates

```python
with LISADataAnalyzer('...h5') as analyzer:
    # Get AET channel noise covariance
    aet_noise = analyzer.get_noise_estimates('AET')
    
    # Get frequency grid
    freqs = analyzer.get_frequency_grid()  # 10 μHz - 1 Hz, 1000 points
```

---

## 📚 Dataset Information

### Key Parameters

| Attribute | Value |
|-----------|-------|
| **Time span** | 2.00 years (730.51 days) |
| **Sampling rate** | 4 Hz |
| **Data points** | 252,465,200 |
| **TDI channels** | X2, Y2, Z2, A2, E2, T2 |
| **eta channels** | eta_12, eta_13, eta_21, eta_23, eta_31, eta_32 |
| **Orbit data** | 3 spacecraft positions & velocities |
| **Noise estimates** | AET, XYZ, eta covariance matrices |

### Physical Content

The dataset contains simulated LISA observations including:
1. **Galactic Binaries** - Compact binary systems in our galaxy
2. **Stellar-Mass Black Hole Binaries (SMBHB)** - ~10-100 M☉
3. **Massive Black Hole Binaries (MBHB)** - ~10⁶-10⁷ M☉
4. **Extreme Mass-Ratio Inspirals (EMRI)** - Small bodies orbiting supermassive black holes

---

## 🔗 Resources

- **Data Source**: [Zenodo Record 24786783](https://zenodo.org/records/24786783)
- **LISA Mission**: https://lisa.nasa.gov/
- **ESA LISA**: https://www.cosmos.esa.int/web/lisa
- **h5py Documentation**: https://docs.h5py.org/

---

## 📝 Citation

If you use this toolkit or dataset, please cite:

```bibtex
@dataset{lisa_cd1l_2024,
  title={LISA DDPC CD1L Dataset},
  author={LISA DDPC},
  year={2024},
  publisher={Zenodo},
  doi={10.5281/zenodo.24786783},
  url={https://zenodo.org/records/24786783}
}
```

---

## 📄 License

This analysis toolkit is provided for scientific research and educational purposes.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

---

**Last Updated**: 2026-12-10  
**Repository**: https://github.com/iphysresearch/lisa-ddpc-CD1L
