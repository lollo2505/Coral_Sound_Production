import soundfile as sf # read in .wav files
import numpy as np # vector/matrix calculation
from pathlib import Path # working with file paths

"""
Remove DC-Offset of an audio signal by subtracting the median of the signal 

    Parameters: 
    -----------
    data: audio signal -> numpy array

    Return:
    -------
    offset_data: cleaned audio signal -> numpy array

"""
def dc_offset(data: np.ndarray):
    median = np.median(data)
    offset_data = data - median

    return offset_data

def calibrate_hydrophone(data: np.ndarray, calib: float):
    """
    calibration of audio signals detected by hydrophones
    converting amplitude to real sound pressure in (μPa)

    Parameters: 
    -----------
    data: audio signal -> numpy array
    calib: calibration factor in db re FS/μPa -> float

    Return:
    -------
    data_calib: calibrated audio signal as numpy array
    """
    
    calib = 1 / (10 ** (calib / 20))
    data_calib = data * calib

    return data_calib