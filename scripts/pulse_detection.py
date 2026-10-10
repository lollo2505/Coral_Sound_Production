import calibrate as calib # calibrate audio signal
import spectrogram as spec
import soundfile as sf # read in sound data 
import pandas as pd # data frames
from scipy.signal import hilbert
import numpy as np
import time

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
    # absolute envelope values
    envelope = np.abs(hilbert(data)) 

    # smoothing over window of envelope values
    smooth = np.convolve(envelope, 
                         np.ones(window)/window, 
                         mode = "same") 
    return smooth

def pulse_detection(data: np.ndarray, trigger: float, reset: float, sr: int, data_start: float, distance: float):
    """
    Detection of audio pulses

    A Schmitt trigger was developed to detect envelope pulses in a one-dimensional NumPy array.
    A pulse is detected when the signal exceeds a trigger value.
    The pulse ends when the signal falls below a reset value.
    Note that the reset value must be lower than the trigger value.
    The distance value is required to check whether two peaks are too close together.
    This can be an issue if you want to capture possible ringing after a pulse.
    The distance parameter considers the start of a pulse as the beginning of the ringing period, rather than the time of the maximum envelope value.

    Parameters:
    ----------- 
    data: envelope as numpy array
    trigger: envelope trigger threshold -> start of a pulse
    reset: envelope reset threshold -> end of a pulse
    sr: sample rate in Hz
    data_start: start time of an audio signal in seconds (necessary for audio file segments)
    distance: time distance between 2 peaks in seconds

    Return: 
    -------
    df: pd.DataFrame 
            contains: 
                start_s: Timestamp of a pulse start in seconds
                mid_s: Timestamp of the pulses mid in seconds
                end_s: Timestamp of the pulse end in seconds
                peak_pos: The index of the peak in the envelope array
                peak_env: max. envelope of the peak
                time_peak: timestamp of the peak envelope
                duration_s: The duration of the pulse between start_s and end_s in seconds
    """

    triggered = False
    refractory = False
    time = np.arange(len(data)) / sr + data_start
    distance_samples = int(distance * sr)

    # lists of values stored later in data frame  
    starts = []
    ends = []
    mids = []
    peaks = []
    time_peaks = []
    durations = []
    peak_positions = []


    for i in range(len(data)):

        if refractory == True:
            if i - last_peak > distance_samples:
                refractory = False

        if data[i] > trigger and triggered == False and refractory == False:
            triggered = True
            start = i

        elif data[i] < reset and triggered == True:
            end = i
            triggered = False
            last_peak = start
            refractory = True

            mid = (start + end) //2
            peak_pos = start + np.argmax(data[start:end+1]) 
            time_peak = time[peak_pos]
            peak = np.max(data[start:end+1])
            duration = end - start

            # append all needed values to a given list
            starts.append(start)
            ends.append(end)
            mids.append(mid)
            peak_positions.append(peak_pos)
            peaks.append(peak)
            time_peaks.append(time_peak) 
            durations.append(duration)

    

    df = pd.DataFrame({
            "start_s": np.array(starts) / sr + data_start,
            "mid_s": np.array(mids) / sr + data_start,
            "end_s": np.array(ends) / sr + data_start,
            "peak_pos": np.array(peak_positions) + data_start * sr,
            "peak_env": np.array(peaks),
            "time_peak_s": np.array(time_peaks),
            "duration_s": np.array(durations) / sr
        })
    
    return df

# pulse detection stored in pandas data frame
def pulse_df(file: str, sr:int, start:float, stop:int, trigger:float, reset:float, distance:float, hilbert_ws:int, filter_cut:float):
    '''
    params:
    -------
    file: String path to audio file
    sr: int sample rate in Hz
    start: float seconds to set start of the file
    stop: float seconds to set end of the file
    trigger: float trigger value
    reset: float reset value
    distance: float seconds as distance between 2 peaks
    hilbert_ws: int smoothing samples for envelope
    filter_cut: cut off frequency for filtering in Hz
    '''

    list_segments = [] # stores pulses of each segment as data frame 

    # calculate samples in each segment
    segment_samples = int(sr * 60.0)
    current_time = start
    segment = 0
    trigger = trigger
    reset = reset
    distance = distance

    # parse audio file
    #for i in 
    with sf.SoundFile(file) as f:

        # skip first 5 minutes
        f.seek(sr * start)

        # skip last 5 minutes
        while f.tell() < f.frames - sr * stop:
            time_start = time.perf_counter()

            # read in current segment
            current_seg = f.read(segment_samples)

            # stop iteration if there are less samples in a segment 
            if len(current_seg) < segment_samples:
                break

            # DC-Offset removal
            current_off = calib.dc_offset(current_seg)

            # Butterworth High-Pass Filter
            current_filtered = spec.butter_hp(data=current_off, order = 4, sr = sr, cutoff = filter_cut)


            # envelope calculation
            current_env = hilbert_smooth(data = current_filtered, 
                                            window = hilbert_ws) 

            # pulse detection
            current_pulse = pulse_detection(data = current_env, 
                                        trigger = trigger, 
                                        reset = reset, 
                                        sr = sr, 
                                        data_start = current_time,
                                        distance=distance)
            current_pulse["segment"] = segment
            # store current time in the file for pulses
            current_time = current_time + 60

            # append segment values to list and store a new column with the current segment number
            list_segments.append(current_pulse)
            segment = segment + 1

            time_end = time.perf_counter()

            print(f"Pulse detection in segment {segment}: {time_end - time_start:.8f} seconds\n")            
    df = pd.concat(list_segments, ignore_index=True)
    return(df)