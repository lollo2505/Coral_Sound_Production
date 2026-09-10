import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import soundfile as sf
from scipy.signal import spectrogram,stft, istft, butter, sosfiltfilt
import pulse_detection as pulse
from pathlib import Path # working with file paths
import argparse # command line arguments
import yaml # import config files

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

def frequency_cutoff(data: np.ndarray, frequency, sr: int, nperseg: int, noverlap:int, bandstop = False):
    """
    High-Pass filter of a sound signal 

    Parameters:
    ----------- 
    data: audio signal as numpy array
    frequency: cutoff frequency in Hz or bandstop frequency as list
    sr: sample rate in Hz

    Return: 
    -------
    data_filtered:  sound signal after frequency filter as np.ndarray
    """

    # using standard values of R script
    f,_,Z = stft(data, 
                 fs = sr, 
                 nperseg = nperseg, 
                 noverlap = noverlap,
                 window = 'hann_periodic') 
    
    # all frequencies smaller than threshold to 0
    if(bandstop == False):
        Z[f < frequency, :]  = 0
    
    else:
        Z[(f >= frequency[0]) & (f <= frequency[1]), :] = 0

    # back to amplitude values
    _,data_filtered = istft(Z, 
                            fs = sr, 
                            nperseg = nperseg, 
                            noverlap= noverlap)

    return data_filtered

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

    #fig,ax = plt.subplots(figsize=(12,4))
    ax.axhline(trigger, color = "red", linestyle = "--", label = "pulse threshold", alpha = 0.5)
    ax.axhline(reset, color = "green", linestyle = "--", label = "reset threshold", alpha = 0.5)
    ax.plot(time, data)
    ax.set_xlabel("Time [sec]")
    ax.set_ylabel("Envelope [V]")
    # ax.set_yticks(np.arange(0, data.max(), 0.0001))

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
        fig, ax = plt.subplots()#figsize=(12, 4))
    else:
        fig = ax.figure

    #fig, ax = plt.subplots(figsize=(12,4))

    ax.pcolormesh(t, f, Sxx, shading='gouraud')
    ax.set_xlabel("Time [sec]")
    ax.set_ylabel("Frequency [Hz]")
    ax.set_yticks(np.arange(0, y_max, 5000))
    ax.set_title(title)

    return fig, ax

def main():
    ###############################################
    # Command line arguments and Output directory #
    ###############################################
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type = str, required=True)
    args = parser.parse_args()

    #################
    # import config #
    #################
    with open(args.config, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    # output folder
    out = Path(config["output"]["outdir"])
    out.mkdir(parents = True, exist_ok = True)

    #####################
    # read in .wav file #
    #####################

    # restructuring path to wav file
    path = config["input"]["indir"]
    wav = config["input"]["wav"]
    full_path = Path(path) / wav

    # read in .wav file 
    data, sr = sf.read(full_path) 

    # read in PSD and frequency PSD
    psd_freq = np.load(config["input"]["numpy"])

    freq = psd_freq["freq"]
    psd = psd_freq["psd"]

    pulses = pd.read_csv(config["input"]["pulse_df"], sep="\t")

    #################
    # Run functions #
    #################
  
    window_env = int(config["input"]["ws"] * sr)

    for i in range(len(pulses)):
        start = int(pulses.loc[i,"start_s"] * sr) 
        end = int(pulses.loc[i,"end_s"] * sr)

        current_data = data[start:(end +1)]
        
        current_filter = frequency_cutoff(data = current_data, 
                                          frequency = config["input"]["freq"], 
                                          sr= sr)
         
        current_env = pulse.hilbert_smooth(current_filter, window = window_env) 


        # envelope plots
        fig, _ = envelope_plot(data = current_env, 
                               sr = sr, 
                               title = f"pulse {i+1}", 
                               trigger = config["input"]["trigger"], 
                               reset =  config["input"]["reset"])
        
        fig.savefig(out / f"envelope_pulse_{i}.svg")
        plt.close(fig)

        nperseg = int((end - start +1) * 0.5) 
        # spectrograms
        fig2, _ = pulse_spectrogram(data = current_filter, 
                                   sr = sr, 
                                   psd = psd[i], 
                                   freq = freq, 
                                   title = f"pulse {i+1}",
                                   nseg = nperseg)
        
        fig2.savefig(out / f"spectrogram_pulse_{i}.svg")
        plt.close(fig2)

if __name__ == "__main__":
    main()