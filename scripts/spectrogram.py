import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import soundfile as sf
from scipy.signal import spectrogram
import pulse_detection as pulse

def envelope_plot(data: np.ndarray, sr: int, title: str, trigger: float, reset: float):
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

    fig,ax = plt.subplots(figsize=(12,4))
    ax.axhline(trigger, color = "red", linestyle = "--", label = "pulse threshold", alpha = 0.5)
    ax.axhline(reset, color = "green", linestyle = "--", label = "reset threshold", alpha = 0.5)
    ax.plot(time, data)
    ax.set_xlabel("Time in seconds (s)")
    ax.set_ylabel("Amplitude")
    ax.legend()
    ax.set_title(title)

    return fig, ax

def pulse_spectrogram(data: np.ndarray, sr: int, psd: np.ndarray, freq: np.ndarray, title: str):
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

    f, t, Sxx = spectrogram(window = 'hann', x = data, fs = sr)

    fig, ax = plt.subplots(figsize=(12,4))

    ax.pcolormesh(t, f, Sxx, shading='gouraud')
    ax.set_xlabel("Time [sec]")
    ax.set_ylabel("Frequency [Hz]")
    ax.set_ylim(0, (freq[psd.argmax()]+1000))
    ax.set_title(title)

    return fig, ax

