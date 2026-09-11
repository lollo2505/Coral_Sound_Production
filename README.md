# Coral Sound Production
## path structure
```text
Coral_Sound_Production/
├── configs/  # Configuration files for Python scripts
├── data/ # storing experimental metadata and results
|   ├── metadata/  
|   └── workflow.drawio
├── env/  # How to use a conda environment
├── pics/ # images for project documentation
├── scripts/ # Workflow scripts
└── README.md # Project overview 
```
## Introduction
A coral is a sessile cnidarian that lives in symbiosis with microalgae, known as zooxanthellae, and a complex microbiome, collectively referred to as the coral holobiont. Especially in tropical regions, stony corals form extensive reef systems that provide a vital habitat for a wide variety of species. Although corals are sessile organisms, mechanisms of non-contact communication are known to exist. These mechanisms include chemical signaling and those mediated by the reflection of light from neighboring corals. In the field of bioacoustics, it is well known that healthy and degraded reefs differ acoustically and that coral larvae are attracted to low-frequency sounds typical of healthy reefs. These findings suggest that sound has a certain effect on corals, raising the question of whether corals not only respond to sound but may even be capable of producing sound themselves.  
## Experimental Design 

<p align="left">
  <img src="pics/experimental_design.png" height = "600" width="800">
</p>

<p align="left">
  <img src="pics/duncan_exp_design.jpeg" height = "582" width="800">
</p>

### Overview of the used corals
| sample | species |
|:------:|:-------:|
| dunca | Duncanopsammia spec. |
| xenia | Xenia spec. |
| stylo | Stylophora spec. |
| blank | no coral |
| control | dead coral skeleton |

To investigate the potential for sound production in corals, fragments of three stony corals were isolated in aquariums, and two hydrophones, known as sound traps, were installed in the aquariums to record sounds. To filter out background noise and study genuine coral sounds, a blank sample and a dead coral were used as control samples. The sounds were recorded either during the day or at night, and the water temperature was also measured. Each sample was studied for about an hour.

## Introduction to acoustic analysis
To analyze audio data, you need to understand the basic properties of sound waves, digital conversion, and audio data processing. In this section, I summarize these topics based on Valerio Velardo’s [AudioSignalProcessingForML](https://github.com/musikalkemist/AudioSignalProcessingForML.git) project.  

### What is sound?
* sound is produced by vibration
* oscillation that travels through a medium 
* the medium gets deformed &rarr; travel of energie not medium
* a sound wave is the (a-)periodic (de-)compression of medium 
* a sound wave can described mainly with amplitude and frequency 

### Period, Frequency, Amplitude, Phase?
* Period: Amount of time between two wave peaks or dips
* Frequency: amount of peaks or dips by a second (inverse of the period)
* amplitude: value of wave peak or dip 
* phase: position of a wave at a given time

<p align="left">
  <img src="pics/amplitude_period_phase.png" height = "400" width="550"/> 
</p>


### Power, Intensity & Loudness
* sound power: energy per unit of time emitted by a sound source in all directions in *Watt* (W)
* sound intensity: sound power per unit area (W/m²) 
* threshold of human hearing (TOH): 10⁻¹² W/m²
* intensity level on logarithmic scale &rarr; ratio between two intensity levels (reference mostly TOH) in *decibels* (dB)
* Loudness: Subjective perception of sound intensity based on duration & frequency of a sound in *phons*

| Source | Intensity | Intensity level | x TOH |
|:------:|:---------:|:---------------:|:-----:|
| Threshold of hearing (TOH) | 10⁻¹² | 0 dB | 1 |
| Whisper | 10⁻¹⁰ | 20 dB | 10² |
| Normal conversation | 10⁻⁶ | 60 dB | 10⁶ |
| Threshold of pain | 10 | 130 dB | 10¹³ |
| Jet take off | 10² | 140 dB | 10¹⁴ |
| perforation of eardrum | 10⁴ | 160 dB | 10¹⁶ |

Müller, FMP, Springer 2015

### Audio Signal Processing
* converting analog to digital signal (ADC) &rarr; **Sampling** and **Quantization** &rarr; **Pulse-code modulation**

#### Pulse-code Modulation
* Sampling: samples of amplitude values for a given time (discrete instead of continuously)
* more samples = higher resolution
* sample rate (sr): amount of samples per second in Hz
* Nyquist frequency (fN): upper sound frequency possible is half the sample rate (sr/2) &rarr; **Aliasing**
* Quantization: resolution of amplitude values (discrete instead of continuously) &rarr; number of bits 
* dynamic range: difference between highest and smallest amplitude value possible &rarr; loudness range 

<p align="left">
  <img src="pics/sampling_quantization.png" height = "400" width="850" />
</p>

#### Audio Features: Signal domains
* Time domain: Information of amplitude by a given time (direct audio signal)
* Frequency domain: Information of different frequencies of a sound after Fourier transformation
* combining of frequency and time possible (spectrogram)

#### Extract Time-domain features
* Framing: building frames of overlapping sound samples &rarr; audio chunks
* typical values for a frame: 256 - 8192 samples
* Duration of a frame: $d_f = \frac{1}{s_r} \cdot K$ (inverse of sample rate $s_r$ multiplied with frame size K)
* kind of aggregating snapshots (using fitting metrics)

#### Extract Frequency-domain features
* Fourier transform 
* investigating components of frequencies of a given sound (magnitude)
* **Spectral leakage**: discontinuities in period on the ends of a sound signal (not integer value for period)
    * leads to peaks in high frequency domains even when those frequencies are not in the sound signal
    * **Windowing**: Apply a window function to each frame to clear discontinuities and generates periodic signal
    * often used: *Hann window*
* windowing leads to signal loss on the ends of a frame
* solution: **overlapping frames** by a selected **hop length**

<p align="left">
  <img src="pics/hop_length.png" height = "400" width="550">
</p>

#### Time-domain metrics
* **Amplitude envelope (AE)**
    * maximal amplitude $AE$ of all samples in a frame $t$ for all frames
    * gives an idea of loudness
    * sensitive to outliers
* **Root-mean-square energy (RMS)**
    * root mean square of all samples in a frame
    * sum of energy for all samples in frame t, apply a mean value and square-root them
    * less sensitive to outliers
* **Zero-crossing rate (ZCR)**
    * number of times a signal crosses the x-axis

### Fourier Transform
* Decompose a complex sound into its frequency components
* from time to frequency domain
* idea: compare a signal with sinus curves of various frequencies
* comparison gives a magnitude level that indicates the similarity of a frequency in the complex signal
* magnitude is the area between two waves &rarr; bigger area = bigger magnitude 
* need to optimize the phase for comparison to get the biggest area possible &rarr; phase which maximizes the area

#### Discrete Fourier Transform
* Type of Fourier transform used in digital audio analysis
* Fourier Transformation is defined for continuos values but amplitude and time values are discrete values in audio processing
* discrete values have to be summed up instead of integrating them 
* assumption: time and frequency are not infinite values
* the number of considered frequencies should be the same as the considered samples
    * invertible transformation from time domain to frequency and frequency to time 
    * computational efficient
    &rarr; keeps transformation complete and invertible 
* by plotting the Fourier Transform, you can see symmetry on the two sides of the frequency range &rarr; redundant
    * only consider the first half based on Nyquist frequency
* Discrete Fourier Transform is computationally expensive &rarr; Fast Fourier Transform is a more efficient variant 

<p align="left">
  <img src="pics/DFT_basic_plot.png" height = "400" width="550">
</p>

#### Short-Time Fourier Transform
* Due to the Discrete Fourier Transform, you loose information about the time domain
* Intuition: Using small segments of the audio and perform a Discrete Fourier Transform
* window size: number of samples to apply a window function
* frame size: number of samples to consider at 1 time point
* most of the time: $window\, size = frame\, size$
* hop size: number of samples to hop between frames 
* Outputs: 

| DFT | STFT |
|:---:|:----:|
| vector of frequency bins | matrix of frequency bins and frames |

* number of frequency bins: $frequency\, bins = \frac{frame\, size}{2} + 1$
* number of frames: $\frac{samples - frame\, size}{hop\, size} +1$
* range of frequency is between 0 and Nyquist frequency
* frame size &rarr; how many audio chunks ($2^x$)
    * large frame size: high frequency resolution, low time resolution
    * other way around with small frame size 
* hop size &rarr; number of samples skipping to the next frame ($2^x < frame\, size$)
* Windowing function &rarr; modulating discontinuities (most of the time *Hann* window)
* with the STFT matrix, you can visualize spectrograms &rarr; frequencies with magnitude over time

### Frequency-Domain Audio Features
### Welch's Power Spectral Density (PSD)
### Butterworth Filter
### Hilbert transform & GCC-PHAT


## Analysis of coral sound data 
### Workflow
<p align="left">
  <img src="pics/workflow.png" width="800" height = "540">
</p>

### Filtering Background Noise
To analyze coral sound data, ambient noise must be filtered out. Therefore, audio files from dead corals and the blind controls can be used to determine the noise frequencies. After exporting the general metadata for each WAV file, the WAV files must be calibrated to the actual sound pressure in µPa. After calibration, the PSD can be calculated using Welch’s method to identify relevant frequencies in the control files. These frequency bands can later be used to filter out noise from the actual coral sound data. 

### Sound Detection
To filter out ambient noise, a Butterworth signal filter can be applied to the actual coral sound data after the hydrophones have been calibrated. Subsequently, a high-resolution amplitude envelope can be determined using the Hilbert transform to identify pulses in the coral sound files. Next, a time-delay analysis is required to compare the two hydrophones for each coral sound file and identify consistent pulses originating from the coral, using generalized cross-correlation with phase transformation (GCC-PHAT). 

### Statistical Analysis
## Software
| Software | Version | Reference |
|:--------:|:-------:|:---------:|
| conda | 24.11.3 | https://anaconda.org/ |
| mamba | 1.5.9 | https://github.com/mamba-org/mamba.git |
| Python | 3.12.6 | https://www.python.org/ |
| numpy | 2.1.3 | https://numpy.org |
| soundfile | 0.13.1 | https://github.com/bastibe/python-soundfile | 
| matplotlib | 3.9.2 | https://matplotlib.org | 
| librosa | 0.11.0 | https://librosa.org | 
| scipy | 1.17.1 | https://scipy.org/ |
| pandas | 3.0.3 | https://pandas.pydata.org/ | 