# LISA L1 Dataset Technical Analysis

**Complete Version (Chinese)**: [TECHNICAL_ANALYSIS_zh.md](TECHNICAL_ANALYSIS_zh.md)

---

## Executive Summary

This document provides technical analysis of the LISA (Laser Interferometer Space Antenna) Level-1 (L1) dataset containing 2 years of gravitational wave observations.

**Key Specifications**:
- **File**: mojito_light_731d_0.25s_L1_0_0_20251218T000909441368Z.h5 (35.6 GB)
- **Duration**: 2 years (730.51 days / 63,116,300 seconds)
- **Sampling**: 4 Hz (252,465,200 data points)
- **Data Quality**: 100% valid (no bad samples)

**Key Findings**:
- TDI channel amplitudes: ~10⁻⁴ order of magnitude
- Spacecraft orbits: stable at ~1 AU (heliocentric)
- Light travel times: 8.27-8.33 seconds
- TTL coefficients: zero (idealized data with perfect clock synchronization)

---

## Dataset Overview

### HDF5 File Structure

```
/
├── tdis/              # TDI interferometer data (main science data)
│   ├── X2, Y2, Z2    # Michelson combinations
│   ├── A2, E2, T2    # Sagnac combinations
│   ├── eta_12, ...   # Raw interferometer channels (6 channels)
│   ├── tdi_flags     # Data quality flags
│   └── eta_flags     # eta channel quality flags
│
├── ltts/              # Light travel times
│   ├── ltt_12, ...   # LTT for 6 links
│   └── ltt_derivative_12, ...  # LTT time derivatives
│
├── noise_estimates/   # Noise covariance estimates
│   ├── AET           # 731×1000×3×3 complex
│   ├── XYZ           # 731×1000×3×3 complex
│   └── eta           # 731×1000×6×6 complex
│
├── orbits/            # Spacecraft orbital data
│   ├── sc_position_1,2,3  # 274×3 positions (m)
│   └── sc_velocity_1,2,3  # 274×3 velocities (m/s)
│
├── scet_wrt_tcb/      # Time coordinate conversion
│   └── scet_wrt_tcb_1,2,3  # SCET vs TCB
│
└── ttl/               # Time-transfer link data
    ├── ttl_coefficients/      # 24 datasets (all zero)
    └── ttl_contribution_to_tdis/  # 12 datasets (all zero)
```

**Root Attributes**:
- Laser frequency: 2.816×10¹⁴ Hz (1064 nm)
- Modulation frequencies: [2.401 GHz, 2.400 GHz]
- Pipeline: mojito-signal
- Lolipops version: 0.4.5

---

## TDI Data Analysis

### Time-Delay Interferometry (TDI)

TDI is the technique used by LISA to suppress laser frequency noise (which is ~10⁷ times larger than gravitational wave signals) through carefully designed time-delay combinations.

**Second-generation TDI channels**:
- **X2, Y2, Z2**: Michelson combinations (correspond to three arms)
- **A2, E2, T2**: Sagnac combinations (orthogonal basis)
  - **A** (Anti-symmetric)
  - **E** (Symmetric)
  - **T** (Transponder/Breathing mode)

### Channel Statistics (10M point sample)

| Channel | Mean (×10⁻⁴) | Std (×10⁻⁴) | RMS (×10⁻⁴) | Min (×10⁻³) | Max (×10⁻³) |
|---------|--------------|--------------|--------------|-------------|-------------|
| X2 | 1.55 | 5.17 | 5.40 | -2.61 | 2.76 |
| Y2 | 4.70 | 5.09 | 6.92 | -2.18 | 3.05 |
| Z2 | -6.22 | 4.76 | 7.83 | -3.13 | 2.16 |
| A2 | -5.50 | 5.01 | 7.44 | -3.37 | 2.05 |
| E2 | -5.74 | 5.19 | 7.74 | -3.22 | 2.08 |
| T2 | 0.0164 | 4.82 | 4.82 | -2.41 | 2.54 |

**Observations**:
1. T2 channel has near-zero mean - breathing mode insensitivity to certain noise sources
2. All channels at ~10⁻⁴ magnitude, consistent with L1 data expectations
3. Dynamic range is 3-5× RMS, indicating no significant outliers

### eta Channels

Raw interferometer readouts containing direct effects of light travel time and Doppler shifts. Values are ~10⁶-10⁷, which is why TDI is necessary to reduce to ~10⁻⁴.

---

## Noise Analysis

### Noise Covariance Matrices

Noise estimates provided as covariance matrices capturing:
1. **Frequency dependence**: 1000 log-spaced points, 10 μHz - 1 Hz
2. **Time evolution**: 731 days (one estimate per day)
3. **Channel correlations**: Full covariance (off-diagonal terms)

**AET Noise** (731×1000×3×3):
- Sample diagonal (t=0, f=10 μHz): A: 3.65×10⁻¹⁶, E: 3.66×10⁻¹⁶, T: 6.23×10⁻²¹
- T channel has lowest noise (as expected)

**XYZ Noise** (731×1000×3×3):
- Three Michelson channels have similar noise levels (~2.4×10⁻¹⁶)
- Reflects symmetric constellation configuration

**eta Noise** (731×1000×6×6):
- All channels: 6.44×10⁻⁶ (uniform, indicating instrument symmetry)
- ~10¹⁰ higher than TDI noise - this is why TDI is essential

---

## Orbit Analysis

### LISA Constellation

Three spacecraft form an equilateral triangle constellation, orbiting the Sun in a heliocentric orbit trailing Earth by ~20°.

### Orbital Parameters (Measured)

| Spacecraft | Mean Distance | Distance (AU) | Mean Speed | Speed Std |
|------------|---------------|---------------|------------|-----------|
| SC1 | 1.495×10¹¹ m | 0.9996 | 29.79 km/s | 102.8 m/s |
| SC2 | 1.496×10¹¹ m | 1.0001 | 29.78 km/s | 100.6 m/s |
| SC3 | 1.496×10¹¹ m | 1.0001 | 29.78 km/s | 100.2 m/s |

**Key Features**:
- Orbital radius: ~1 AU (heliocentric orbit)
- Orbital speed: ~30 km/s (close to Earth's 29.78 km/s)
- Speed variation: ~100 m/s standard deviation (orbital ellipticity and constellation breathing)

### Arm Length

Calculated from orbit data:
- L₁₂ ≈ L₁₃ ≈ L₂₃ ≈ 2.5×10⁹ m = 2.5 Gm
- Variation: ±1-3% due to orbital ellipticity and constellation breathing

---

## Light Travel Time (LTT) Analysis

LTT = arm length / c ≈ 2.5×10⁹ m / 3×10⁸ m/s ≈ 8.33 seconds

### LTT Statistics

| Link | Mean (s) | Std (ms) | Min (s) | Max (s) | Variation (%) |
|------|----------|----------|---------|---------|---------------|
| ltt_12 | 8.3265 | 0.849 | 8.3250 | 8.3280 | 0.036 |
| ltt_13 | 8.2685 | 0.179 | 8.2682 | 8.2689 | 0.008 |
| ltt_21 | 8.3258 | 0.828 | 8.3244 | 8.3273 | 0.035 |
| ltt_23 | 8.2950 | 0.601 | 8.2940 | 8.2961 | 0.025 |
| ltt_31 | 8.2695 | 0.160 | 8.2693 | 8.2698 | 0.007 |
| ltt_32 | 8.2967 | 0.599 | 8.2956 | 8.2977 | 0.025 |

**Key Observations**:
1. All LTT values in 8.27-8.33 s range (consistent with 2.5 Gm arms)
2. ltt_12 ≠ ltt_21 (differ by ~0.07 ms) due to:
   - Spacecraft motion during light propagation (relativistic Doppler)
   - Coordinate time vs proper time differences
3. ltt_13 and ltt_31 have smallest variations (~0.16 ms) → most stable arm
4. ltt_12/21 and ltt_23/32 have larger variations (~0.6-0.85 ms) → affected more by orbital breathing

---

## Time-Transfer Link (TTL) Analysis

TTL corrects measurement errors due to clock offsets between spacecraft. In real LISA operations, each spacecraft has an ultra-stable clock, but small clock drifts still exist.

### TTL Coefficients

24 datasets in format: `c_{link}_{signal}_{direction}`
- Links: 12, 13, 21, 23, 31, 32 (6 links)
- Signals: eta, phi (phase and frequency measurements)
- Directions: rx (receiver), tx (transmitter)

**Finding**: All TTL coefficients and contributions are **zero** in this dataset.

**Physical Interpretation**:
1. **Idealized data**: Assumes perfect clock synchronization (no clock noise)
2. **Signal-only**: Dataset focuses on gravitational wave signals, excluding clock noise
3. **Post-processed**: Clock effects already fully corrected before L1 generation

**Real LISA Considerations**:
- In actual LISA data, TTL correction is crucial
- Clock stability requirement: Δf/f < 10⁻¹³ (Allan deviation)
- Uncorrected clock drift would destroy TDI noise suppression

---

## Data Quality Assessment

### Quality Flags

**TDI Flags**: 
- Unique values: [0]
- Count: 252,465,200 (100%)
- Interpretation: Value 0 = valid data

**eta Flags**:
- Unique values: [0]
- Count: 252,465,200 (100%)
- Interpretation: All raw interferometer data marked valid

### Data Integrity Checklist

| Check Item | Status | Notes |
|------------|--------|-------|
| File integrity | ✅ Pass | 35.6 GB, HDF5 structure intact |
| Data point count | ✅ Consistent | All time series 252,465,200 points |
| Quality flags | ✅ 100% valid | No bad sample markers |
| Value ranges | ✅ Reasonable | TDI ~10⁻⁴, eta ~10⁷, LTT ~8s |
| Time continuity | ✅ Continuous | No time gaps |
| NaN/Inf | ✅ None | No non-finite values found |
| Attribute metadata | ✅ Complete | All groups have sampling attributes |

### Overall Assessment: **A+ (Excellent)**

**Strengths**:
1. ✅ 100% valid data markers
2. ✅ No missing values or anomalies
3. ✅ Physical quantities in expected ranges
4. ✅ Well-structured file with complete metadata
5. ✅ 2 years of continuous, uninterrupted data

**Limitations**:
1. ⚠️ Idealized features (TTL=0, perfect clocks) indicate simulated or processed data
2. ⚠️ Not representative of real instrument noise characteristics

**Suitability**:
- ✅ Algorithm development and testing
- ✅ Data analysis method validation
- ✅ Scientific signal extraction research
- ⚠️ Noise characterization studies (note idealization assumptions)
- ⚠️ Systematic error assessment (clock drift, TTL set to zero)

---

## Visualizations

### Time Series (tdi_timeseries_X2.png)

**Data**: 1 hour (14,400 points) of X2 channel
**Observations**:
- Random fluctuations, no obvious periodicity
- Amplitude mainly within ±1×10⁻³, peaks at ±2×10⁻³
- Slight positive offset (mean = 1.55×10⁻⁴)
- Appears Gaussian-distributed
- No jumps, spikes, or data gaps

**Physics**: Combination of gravitational wave signals (e.g., galactic binaries) and instrument noise. Frequency-domain analysis needed to separate different signal components.

### Power Spectral Density (tdi_psd.png)

**Data**: X/Y/Z channels, 1 hour, Welch method (nperseg=4096)
**Observations**:
- Low frequency (< 0.1 Hz): Higher power, steep slope
- Mid frequency (0.1-1 Hz): Relatively flat noise floor
- High frequency (> 1 Hz): Slight power increase (aliasing or sampling effects)
- Three channels very close, indicating good instrument symmetry
- Typical amplitude at 0.1-1 Hz: ASD ~ 10⁻³ Hz⁻¹/²

**Physics**:
- Low-frequency noise: Orbital motion, arm length changes, accelerometer noise
- mHz band: Contains many galactic binary signals (not visible in this high-frequency range)
- Main LISA science band: 0.1 mHz - 100 mHz (lower than shown here)

### Spacecraft Orbits (orbits.png)

**Data**: 274 points, 1585.65 days, 5.79-day sampling
**Features**:
- Equilateral triangle constellation
- Heliocentric orbit at ~1 AU
- 60° inclination relative to ecliptic
- Three trajectories parallel but 120° phase offset
- Orbital period: ~1 year (following Earth)
- Arm length varies ±1-3% (periodic breathing)

**Design Considerations**:
- 60° inclination prevents spacecraft collisions
- Trailing orbit simplifies Earth communication
- Arm length variations require real-time compensation in algorithms

---

## Usage Guide

See [README.md](README.md) for:
- Quick start instructions
- Basic usage examples
- Advanced analysis examples
- Performance optimization tips

**Python Script**: `analyze_lisa_data.py` provides:
- LISADataAnalyzer class (object-oriented design)
- Data reading and statistical analysis
- PSD computation (Welch method)
- Noise estimate extraction
- Orbit data access
- Visualization tools

---

## References

### Documentation
1. LISA-DDPC-SEG-TN-008: Description of CD1L Dataset (included with data)
2. LISA Science Requirements: LISA-ESA-SCI-REQ-002
3. TDI 2.0 Specification: Living Reviews in Relativity

### Resources
- **Data Source**: https://zenodo.org/records/24786783
- **LISA Mission**: https://lisa.nasa.gov/
- **ESA LISA**: https://www.cosmos.esa.int/web/lisa
- **LISA Consortium**: https://www.lisamission.org/

### Python Libraries
- h5py: https://docs.h5py.org/
- NumPy: https://numpy.org/doc/
- SciPy: https://docs.scipy.org/
- Matplotlib: https://matplotlib.org/

---

## Terminology

| Term | Full Name | Description |
|------|-----------|-------------|
| LISA | Laser Interferometer Space Antenna | Space-based GW detector |
| TDI | Time-Delay Interferometry | Laser noise suppression technique |
| LTT | Light Travel Time | Photon travel time between spacecraft |
| TTL | Time-Transfer Link | Clock offset correction system |
| L1 | Level-1 | Calibrated data product |
| PSD | Power Spectral Density | Frequency-domain power distribution |
| ASD | Amplitude Spectral Density | √PSD |
| GB | Galactic Binary | Binary systems in Milky Way |
| MBHB | Massive Black Hole Binary | 10⁶-10⁷ M☉ binaries |
| EMRI | Extreme Mass-Ratio Inspiral | Small body orbiting SMBH |

---

**Document Version**: 1.0  
**Last Updated**: 2026-12-10  
**Complete Analysis (Chinese)**: [TECHNICAL_ANALYSIS_zh.md](TECHNICAL_ANALYSIS_zh.md)
