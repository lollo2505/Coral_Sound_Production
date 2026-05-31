import soundfile as sf
import numpy as np
from scipy.signal import welch

def welch_PSD(data: np.ndarray, sr: int, ws: float = 1.0, overlap: float = 0.5):
    """
    calculate Welch's power spectral density

    Parameters:
    ----------- 
    data: calibrated audio signal as numpy array
    sr: sample rate in Hz 
    ws: window size in seconds
    overlap: overlapping windows between 0 and 1.0 

    Return: 
    -------
    freq: frequencies in Hz
    psd: PSD in uPa² / Hz
    psd_dB: PSD in dB re 1 uPa² / Hz (dB scaled)
    """

    s_per_w = int(ws * sr) # samples in 1 window 
    n_overlap = int(s_per_w * overlap) # number of overlapping windows
    
    # Welch's PSD
    freq, psd = welch(x = data, 
                      fs = sr, 
                      window = "hann",
                      nperseg = s_per_w, 
                      noverlap = n_overlap, 
                      scaling = "density")

    psd_dB = 10 * np.log10(psd + 1e-30) # dB scaled PSD

    return freq, psd, psd_dB

def welch_PSD_segments(data: np.ndarray, sr: int, ws: float = 1.0, overlap: float = 0.5, seg_duration: float = 60.0):
    """
    calculate Welch's power spectral density in small audio segments

    Parameters: 
    -----------
    data: calibrated audio signal as numpy array
    sr: sample rate in Hz
    ws: window size in seconds
    overlap: overlapping windows between 0 and 1.0
    seg_duration: duration of a segment to perform the PSD on (in seconds)

    Return: 
    -------
    freq: frequencies in Hz
    psd_array: PSD values for each segment in uPa² / Hz (ndarray)
    psd_dB_array: PSD values for each segment in dB re 1 uPa² / Hz (dB scaled) (ndarray)
    """
    n_samples = len(data) # number of samples in the file
    samples_per_seg = int(sr *seg_duration) # how many samples in one segment
    n_segments = n_samples // samples_per_seg # number of segments
    psd_list = [] # stores PSD values for each segment
    psd_dB_list = [] # stores PSD values for each segment but dB scaled

    for i in range(n_segments):
        current_seg = data[i * samples_per_seg : (i + 1) * samples_per_seg] # for each sliced segment...
        _, psd ,psd_dB = welch_PSD(current_seg, sr, ws, overlap) # psd will be calculated and... 
        psd_list.append(psd) # appended to the segments lists
        psd_dB_list.append(psd_dB) 
    
    freq, _, _ = welch_PSD(current_seg, sr, ws, overlap) # the frequency will be saved too (the same for each segment)

    psd_array = np.array(psd_list) # PSD list converted to numpy array
    psd_dB_array = np.array(psd_dB_list)

    return freq, psd_array, psd_dB_array
