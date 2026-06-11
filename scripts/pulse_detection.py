import soundfile as sf # read in .wav files
from scipy.signal import hilbert, stft, istft
import numpy as np
import pandas as pd
from pathlib import Path # working with file paths
import argparse # command line arguments
import yaml # import config files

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

    # using standard values of R script
    f,_,Z = stft(data, 
                 fs = sr, 
                 nperseg= 1024, 
                 noverlap= 768) 
    
    # all frequencies smaller than threshold to 0
    
    Z[f < frequency]  = 0

    # back to amplitude values
    _,data_filtered = istft(Z, 
                            fs = sr, 
                            nperseg = 1024, 
                            noverlap= 768)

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
    # absolute envelope values
    envelope = np.abs(hilbert(data)) 

    # smoothing over window of envelope values
    smooth = np.convolve(envelope, 
                         np.ones(window)/window, 
                         mode = "same") 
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

    time = np.arange(len(data)) / sr + data_start # transform samples to time points in seconds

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
        "start_s": np.array(starts) / sr + data_start,
        "mid_s": np.array(mids) / sr + data_start,
        "end_s": np.array(ends) / sr + data_start,
        "peak_amp": np.array(peaks),
        "time_peak_s": np.array(time_peaks),
        "duration_s": np.array(durations) / sr
    })

    return df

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

    n_samples = data.size # number of samples in the audio file
    seg_duration = config["input"]["segment_duration"] #  duration of an audio segment in seconds
    samples_per_seg = int(sr *seg_duration) # number of samples per segment
    n_segments = n_samples // samples_per_seg # number of segments in whole audio file
    
    list_segments = [] # stores pulses of each segment as data frame 

    window_env = int(config["input"]["ws"] * sr)

    for i in range(n_segments):
        # data subset of current segment starting from 0
        current_seg = data[i *samples_per_seg : (i+1) *samples_per_seg] 

        # High Pass filtering
        current_filter = frequency_cutoff(data = current_seg, 
                                          frequency = config["input"]["freq"], 
                                          sr= sr) 
        
        # envelope calculation
        current_env = hilbert_smooth(data = current_filter, 
                                     window = window_env) 
        
        # pulse detection
        current_pulse = pulse_detection(data = current_env, 
                                        trigger = config["input"]["trigger"], 
                                        reset = config["input"]["reset"], 
                                        sr = sr, 
                                        data_start = i*seg_duration)
        
        # append segment values to list and store a new column with the current segment number
        list_segments.append(current_pulse)
        list_segments[i]["segment"] = np.full(len(list_segments[i]), i)

    # merge all segment data frames 
    df_all = pd.concat(list_segments, ignore_index=True)

    # extract file name of file path without .wav ending
    filename = str(config["input"]["wav"])
    filename_list = filename.split(".")
    base_name = ".".join(filename_list[0:len(filename_list)-1])

    # store data frame
    df_all.to_csv(out / f"pulses_{base_name}_trigger_{config["input"]["trigger"]}.tsv", sep = "\t")
    

if __name__ == "__main__":
    main()