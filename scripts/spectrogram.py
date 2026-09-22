import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import spectrogram, butter, sosfiltfilt, welch

def butter_hp(data: np.ndarray, order: int, sr:int, cutoff: float):
    """
    Butterworth High Pass Filter of a sound signal

    Parameters:
    -----------
    data: audio signal as numpy array
    order: Order of the Butterworth design
    sr: sample rate in Hz
    cutoff: Filtering frequency in Hz 
    """
    sos = butter(N = order, fs = sr, Wn = cutoff, output = "sos", btype = "highpass")
    data_filtered = sosfiltfilt(sos = sos, x = data)

    return data_filtered

def welch_PSD(data: np.ndarray, sr: int, ws: int = 128, overlap: float = 0.5):
    """
    calculate Welch's power spectral density

    Parameters:
    ----------- 
    data: calibrated audio signal as numpy array
    sr: sample rate in Hz 
    ws: window size in samples
    overlap: overlapping windows between 0 and 1.0 

    Return: 
    -------
    freq: frequencies in Hz
    psd: PSD in uPa² / Hz
    psd_dB: PSD in dB re 1 uPa² / Hz (dB scaled)
    """
    n_overlap = ws * overlap # overlapping samples
    # Welch's PSD
    freq, psd = welch(x = data, 
                      fs = sr, 
                      window = "hann",
                      nperseg = ws, 
                      noverlap = n_overlap, 
                      scaling = "density")

    psd_dB = 10 * np.log10(psd + 1e-30) # dB scaled PSD

    return freq, psd, psd_dB

def PSD_plot(psd_result: np.ndarray, freq: np.ndarray, title: str, ax = None):
    """Build a periodogram of PSD

    Parameters:
    -----------
    psd_result: dB-scaled PSD result as numpy array after using welch_PSD() or welch_PSD_segments()
    freq: frequency values as numpy array after PSD calculation
    """
    segments = psd_result.ndim > 1

    if segments == True:
        psd_result = np.median(psd_result, axis=0)
    
    if psd_result.size > 100000:
        steps = psd_result.size // 100000
        psd_result = psd_result[::steps]
        freq = freq[::steps]

    if ax is None:
        fig, ax = plt.subplots()#figsize=(12, 4))
    else:
        fig = ax.figure

    ax.set_xlabel("Frequency [Hz]")
    ax.set_ylabel("PSD [dB re 1 μPa²/Hz]")
    ax.plot(freq, psd_result)
    ax.set_xticks(np.arange(0,freq.max(), 5000))
    ax.tick_params(axis="x", labelrotation=60)
    ax.set_yticks(np.arange(int(psd_result.min()), np.ceil(psd_result.max()), 2))

    ax.set_title(title)
    return fig, ax

def envelope_plot(data: np.ndarray, sr: int, title: str, trigger: float, reset: float, ax = None):
    '''
    Amplitude Envelope plot of a given pulse envelope

    Parameters:
    ----------- 
    data: envelope of a pulse as numpy array
    sr: sample rate of the audio file
    title: plot title as string
    trigger: trigger value of a pulse
    reset: rest value of a pulse

    Return: 
    -------
    fig, ax: envelope plot as matplotlib.pyplot object
    '''

    time = np.arange(len(data)) / sr

    if ax is None:
        fig, ax = plt.subplots()#figsize=(12, 4))
    else:
        fig = ax.figure

    ax.axhline(trigger, color = "red", linestyle = "--", label = "pulse threshold", alpha = 0.5)
    ax.axhline(reset, color = "green", linestyle = "--", label = "reset threshold", alpha = 0.5)
    ax.plot(time, data)
    ax.set_xlabel("Time [sec]")
    ax.set_ylabel("Envelope [V]")

    ax.legend()
    ax.set_title(title)

    return fig, ax

def pulse_spectrogram(data: np.ndarray, sr: int, nseg: int, psd: np.ndarray, freq: np.ndarray, title: str, ax = None):
    '''
    Spectrogram of a given pulse

    Parameters:
    ----------- 
    data: pulse as numpy array
    sr: sample rate of the audio file
    psd: 
    freq: frequencies of a signal out of PSD calculation
    title: plot title as string

    Return: 
    -------
    fig, ax: spectrogram as matplotlib.pyplot object
    '''

    cum = np.cumsum(psd) / np.sum(psd)
    y_max = freq[np.searchsorted(cum, 0.95)] + 1000

    f, t, Sxx = spectrogram(window = 'hann', x = data, fs = sr, nperseg = nseg)

    if ax is None:
        fig, ax = plt.subplots()
    else:
        fig = ax.figure

    ax.pcolormesh(t, f, Sxx, shading='gouraud')
    ax.set_xlabel("Time [sec]")
    ax.set_ylabel("Frequency [Hz]")
    ax.set_yticks(np.arange(0, y_max, 5000))
    ax.set_title(title)

    return fig, ax