## Introduction to Acoustic Analysis
To analyze audio data, it is important to understand the basic properties of sound waves, digital conversion, and audio data processing. In this section, I summarize these topics, drawing in part on Valerio Velardo’s project [AudioSignalProcessingForML](https://github.com/musikalkemist/AudioSignalProcessingForML.git).

### What is Sound?
Sound is produced by vibrations and propagates as a mechanical wave through a medium. It is not the medium itself that is transported, but rather energy in the form of periodic or aperiodic compressions and rarefactions. A sound wave can be described physically primarily by two quantities: amplitude and frequency. The amplitude indicates the magnitude of the displacement, while the frequency indicates how quickly the oscillation repeats.

### Period, Frequency, Amplitude & Phase
Four basic terms are used to describe sound waves in more detail:
* **Period**: The time between two consecutive wave crests (or troughs).
* **Frequency**: The number of wave crests (or troughs) per second. It is the reciprocal of the period and is measured in hertz (Hz).
* **Amplitude**: The maximum deviation of the wave from its rest position—that is, the height of a wave crest or trough.
* **Phase**: The current position of a wave within an oscillation cycle at a specific point in time.

<p align="left">
  <img src="../pics/amplitude_period_phase.png" height = "600" width="800"/> 
</p>

<p align="left">
  <img src="../pics/phase.gif" height = "600" width="800"/> 
</p>

Phase visualization of **Becarlson** on Wikimedia Commons

### Power, Intensity & Loudness
* **Sound Power**: Energy per unit of time emitted by a sound source in all directions (unit: watt, W).
* **Sound Intensity**: Sound power per unit area (unit: W/m²).
* **Threshold of Hearing** (**TOH**): 10⁻¹² W/m²—the lowest intensity still perceptible to humans.
* **Intensity level**: Expressed logarithmically in decibels (dB) as the ratio between two intensity values (usually relative to the threshold of hearing).
* **Loudness**: Subjective perception of sound intensity, depending on duration and frequency (unit: phon).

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
An analog audio signal is converted into a digital signal using an analog-to-digital converter (ADC). This process involves sampling and quantization and is known as pulse-code modulation (PCM).

#### Pulse-code Modulation
Sampling: The process of measuring amplitude values at discrete time points (rather than continuously). More samples mean higher resolution.
* **Sample rate** (**sr**): The number of samples per second (unit: Hertz, Hz).
* **Nyquist frequency** (**f_N**): The highest possible frequency that can be captured is half the sample rate (f_N = sr/2). If the frequency falls below this limit, aliasing occurs.
* **Quantization**: Discretization of amplitude values; determined by the number of bits.
* **Dynamic Range**: Difference between the largest and smallest representable amplitude values; determines the range of volume that can be captured. 

<p align="left">
  <img src="../pics/sampling_quantization.png" height = "600" width="800" />
</p>

Image of **Drhan84** on Wikimedia Commons

#### Audio Features: Signal Domains
* **Time Domain**: Information about the amplitude at a given point in time (direct audio signal).
* **Frequency Domain**: Information about the frequency components present after a Fourier transform.
* **Combination**: Time and frequency information can be displayed together, e.g., as a spectrogram.

#### Extract Time-domain Features
* **Framing**: Dividing the signal into overlapping frames (audio chunks).
    * Typical frame sizes: 256–8192 samples.
* **Frame duration**: Inverse of the sample rate $s_r$​ times the frame size K.

    $d_f = \frac{1}{s_r} \cdot K$

Frames serve as aggregated “snapshots” of the signal, from which appropriate metrics are calculated.

#### Extract Frequency-domain Features
* **Fourier Transform**: Decomposes a signal into its frequency components (magnitude).
* **Spectral Leakage**:
    * Occurs due to discontinuities at the frame boundaries when the period length does not fit exactly into the frame.
    * Leads to artificial peaks in the high-frequency range, even though these frequencies are not present in the signal.
* **Windowing**:
    * Applying a window function (e.g., *Hann* window) to each frame to reduce discontinuities and generate a periodic signal.
    * However, this results in signal loss at the frame edges.

* **Solution**: Overlapping frames with a defined hop length to minimize information loss.

<p align="left">
  <img src="../pics/hop_length.png" height = "500" width="800">
</p>

Jeon, Hohyub & Jung, Yongchul & Lee, Seongjoo. (2020). Area-Efficient Short-Time Fourier Transform Processor for Time–Frequency Analysis of Non-Stationary Signals. Applied Sciences. 10. 7208. 

#### Time-domain Metrics
Time-based features are calculated directly from the audio signal in the time domain. Three commonly used metrics are amplitude envelope, root-mean-square energy, and zero-crossing rate.
* **Amplitude Envelope** (**AE**): The amplitude envelope describes the maximum amplitude value of all samples within a frame. For each frame $t$, the largest sample value is taken as the $AE$ value.
    * Provides an initial impression of a signal’s volume.
    * However, it is sensitive to outliers, as even a single very large sample value can significantly influence the result.
* **Root-Mean-Square Energy** (**RMS**): The RMS value is the square root of the mean of the squared sample values in a frame $t$.
    * Calculation: All samples in the frame $t$ are squared, the mean is calculated, and then the square root is taken.
    * RMS is less sensitive to outliers than the Amplitude Envelope, since extreme values are attenuated by averaging.
* **Zero-Crossing Rate** (**ZCR**): The zero-crossing rate indicates how often a signal crosses the zero line (x-axis) within a frame.
    * High ZCR values indicate frequent sign changes and typically occur in high-frequency or noise-like signals.

### Fourier Transform
The Fourier transform breaks down a complex audio signal into its individual frequency components, thereby converting it from the time domain to the frequency domain. The basic idea: The signal is compared to sine waves of various frequencies. For each test frequency, a measure of similarity is obtained—the magnitude. This corresponds to the area between the two waves: the larger the area, the more strongly that frequency is represented in the signal. To obtain the largest possible area (and thus the best match), the phase of the test sine wave is optimized to maximize the area.

#### Discrete Fourier Transform
The Discrete Fourier Transform is the form of the Fourier transform used in digital audio analysis. While the classical Fourier transform is defined for continuous values (using integration), audio processing involves discrete amplitude and time values. Therefore, the values are summed rather than integrated.  

Important assumptions and properties:
* Time and frequency are considered finite.
* The number of frequencies considered should be equal to the number of samples considered.
* This ensures that the transformation remains complete and invertible (from time to frequency and back).
* The calculation remains efficient.
* When plotting the DFT, symmetry around the center of the frequency domain becomes apparent; the second half is redundant.
* Therefore, only the first half up to the *Nyquist* frequency is usually considered.

The DFT is computationally intensive. A more efficient variant is the **Fast Fourier Transform** (**FFT**).
<p align="left">
  <img src="../pics/example_sound.png" height = "600" width="800">
</p>

<p align="left">
  <img src="../pics/DFT_basic_plot.png" height = "600" width="800">
</p>

Potential sound of *Duncanopsammia axifuga* visualized using **Audacity**. 

#### Short-Time Fourier Transform
With the DFT, temporal information is lost because the entire signal is transformed as a whole. The Short-Time Fourier Transform solves this problem by dividing the signal into small segments and performing a DFT on each segment.
Key Terms:
* **Window Size**: The number of samples to which a window function is applied.
* **Frame Size**: The number of samples considered at any given time.
    * In practice, the following usually holds: window size = frame size.
* **Hop Size**: The number of samples skipped between two consecutive frames.
* **Number of Frequency Bins**:  
        $\frac{frame\, size}{2} + 1$
* **Number of Frames**:  
        $\frac{samples - frame\, size}{hop\, size} +1$
* The frequency range extends from 0 to the Nyquist frequency.

Effect of the Parameters:
* Frame Size (often chosen as a power of 2, e.g., 512, 1024, 2048):
* Large frame size leads to high frequency resolution, but low time resolution.
* Small frame size leads to high time resolution, but low frequency resolution.
* Hop Size (also often a power of 2, but smaller than the frame size): Determines how many samples are skipped to the next frame.
* Window function: Used to smooth out discontinuities at the frame boundaries; the *Hann* window is most commonly used.

A spectrogram can be visualized from the resulting STFT matrix: It shows frequencies and their magnitudes over time.

### Frequency-Domain Audio Features
Frequency-domain features are acoustic parameters calculated using a Fourier transform or short-time Fourier transform (STFT). They make it possible to interpret and compare the frequency composition of sound signals.
* **Band Energy Ratio** (**BER**): The band energy ratio measures the proportion of a specific frequency band in the total signal.
    * First a frequency band (e.g., 0–1 kHz) is defined.
    * Then the cumulative energy within this band is divided by the total energy of the signal.
    * Typical application: Identifying dominant low, mid, or high frequencies in a sound.
* **Peak Frequency**: The peak frequency is the frequency with the highest energy in the spectrum. It corresponds to the strongest spectral peak.
* **Spectral Centroid**: The spectral centroid describes where the frequencies in a signal are “centered.” This does not necessarily correspond to the peak frequency.
    * The spectral centroid is the weighted average of a sound’s frequencies.
    * Calculation: Each frequency is multiplied by its corresponding energy; the sum of these products is divided by the sum of all energies.
* **Bandwidth**: The bandwidth describes the standard deviation around the spectral centroid and provides information about the typical dispersion of the frequencies.
    * The larger the bandwidth, the more complex a sound is (e.g., in the case of noise, clapping, or other broadband signals).

## In-depth Analytical Methods 
### Butterworth Filter
### Hilbert Transform
The Hilbert transform is used to determine the instantaneous amplitude (the envelope) of a signal. The following explanation outlines the principle as simply as possible, without delving into detailed mathematical derivations. The Hilbert transform builds upon the Fourier transform, which in turn is based on Euler’s formula. To illustrate this, imagine a signal as an oscillation moving along a circular path. In the simplest case, a sound signal can be described by a sine wave that oscillates at a specific frequency between +1 and −1—this motion can be represented as a circle. The amplitude—that is, the current displacement at a given time—can be described as a pointer within this circle. According to Euler’s formula, this pointer can be decomposed into a real and an imaginary part. This leads to the concept of the analytic signal, which consists of a real and an imaginary signal component. This gives rise to an often-overlooked property of Fourier spectral analysis: Due to the composition of the analytic signal, a real signal exhibits both negative and positive frequencies. However, the magnitudes of the corresponding negative frequencies are identical to those of the positive frequencies and are therefore redundant. In the Hilbert transform, the negative frequencies are set to zero and the positive frequencies are doubled. The result is a signal consisting solely of the doubled real component of the signal, which corresponds to the instantaneous envelope of the original signal.

<p align="left">
  <img src="../pics/hilbert_euler.gif" width="800" height = "600">
</p>

AI-generated

### Welch's Power Spectral Density (PSD)
### Dimensionality Reduction
#### Principal Component Analysis (PCA)
#### Uniform Manifold Approximation and Projection (UMAP)
### Clustering
#### K-means
#### DBSCAN / HDBSCAN
### Regression
#### Generalized Linear Mixed Models (GLMM)