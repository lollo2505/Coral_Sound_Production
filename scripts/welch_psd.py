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

#def welch_PSD_segments(data: np.ndarray, sr: int, ws: float = 1.0, overlap: float = 0.5, ):
