from scipy.signal import hilbert, stft, istft
import numpy as np
import pandas as pd

def frequency_cutoff(data: np.ndarray, frequency: float, sr: int):
    """
    High-Pass filter of a sound signal 

    Parameters:
    ----------- 
    data: audio signal as numpy array
    frequency: cutoff frequency in Hz 
    sr: sample rate in Hz

    Return: 
    -------
    data_filtered:  sound signal after frequency filter as np.ndarray
    """

    f,_,Z = stft(data, fs = sr, nperseg= 1024, noverlap= 768) # using standard values of R script
    Z[f < frequency]  = 0

    _,data_filtered = istft(Z, fs = sr, nperseg = 1024, noverlap= 768)

    return data_filtered

def hilbert_smooth(data: np.ndarray, window: int):
    """
    Envelope Calculation after Hilbert Transformation with smoothing window 

    Parameters:
    ----------- 
    data: audio signal as numpy array
    window: number of samples/neighbors to apply a mean envelope

    Return: 
    -------
    smooth:  envelope values as np.ndarray
    """

    envelope = np.abs(hilbert(data)) # absolute envelope values
    smooth = np.convolve(envelope, np.ones(window)/window, mode = "same") # smoothing over window
    return smooth


def pulse_detection(data: np.ndarray, trigger: float, reset: float, sr: int, data_start: float):
    """
    Pulse Detection of Envelope values 

    Parameters:
    ----------- 
    data: envelope as numpy array
    trigger: pulse threshold envelope -> start of a pulse
    reset: pulse threshold to end a pulse signal
    sr: sample rate in Hz
    data_start: start time of an audio signal in seconds (necessary for audio file segments)

    Return: 
    -------
    df:  pd.DataFrane storing time values of start, mid, end, peak of a detected pulse 
            -> also storing the envelope value of a peak and the time duration of a peak 
    """
    triggered = False # check if pulse is detected or not
    
    # lists of values stored later in data frame  
    starts = []
    ends = []
    mids = []
    peaks = []
    time_peaks = []
    durations = []

    time = np.arange(len(data)) / sr + data_start # transform samples to timepoints in seconds

    # over all envelope values...

    for i in range(len(data)):

        # check start of a pulse..
        if data[i] > trigger and triggered == False:
            start = i
            triggered = True
        
        # check end of a pulse
        elif data[i] < reset and triggered == True: 
            end = i
            triggered = False

            # calculate mid sample and peak position and timepoint of peak
            mid = (start + end) // 2
            peak_pos = start + np.argmax(data[start:end+1])
            time_peak = time[peak_pos]

            # calculate peak envelope value
            peak = np.max(data[start:end+1])

            # duration of a triggered pulse
            duration = end - start

            # append all needed values to a given list
            starts.append(start)
            ends.append(end)
            mids.append(mid)
            peaks.append(peak)
            time_peaks.append(time_peak) 
            durations.append(duration)

    # concat lists to a compact data frame
    # here start, mid, end and duration is transformed to seconds

    df = pd.DataFrame({
        "start": np.array(starts) / sr + data_start,
        "mid": np.array(mids) / sr + data_start,
        "end": np.array(ends) / sr + data_start,
        "peak": np.array(peaks),
        "time_peak": np.array(time_peaks),
        "duration": np.array(durations) / sr
    })

    return df
    





