import soundfile as sf # read in .wav files
import numpy as np # vector/matrix calculation
from scipy.signal import welch
import matplotlib.pyplot as plt # basic plots
import matplotlib.pyplot as plt # basic plots
from pathlib import Path # working with file paths
import argparse # command line arguments
import yaml # import config files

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

    #fig, ax = plt.subplots(figsize=(15, 10))
    ax.set_xlabel("Frequency [Hz]")
    ax.set_ylabel("PSD [dB re 1 μPa²/Hz]")
    ax.plot(freq, psd_result)
    ax.set_xticks(np.arange(0,freq.max(), 5000))
    ax.tick_params(axis="x", labelrotation=60)
    ax.set_yticks(np.arange(int(psd_result.min()), np.ceil(psd_result.max()), 2))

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

    #################
    # Run functions #
    #################

    # calculate Welch's PSD
    
    if config["input"]["seg_duration"] is None:
        freq, psd, psd_dB = welch_PSD(data= data, 
                                     sr = sr, 
                                     ws = config["input"]["ws"], 
                                     overlap = config["input"]["overlap"])
    
    elif config["input"]["seg_duration"] > 0: 
        freq, psd, psd_dB = welch_PSD_segments(data= data, 
                                            sr = sr, 
                                            ws = config["input"]["ws"], 
                                            overlap = config["input"]["overlap"],
                                            seg_duration = config["input"]["seg_duration"])
    else:
        print("Error: seg_duration is not a number")

    name_list = full_path.name.split(".")
    name_base = name_list[0] + "." + name_list[1]

    # export results as numpy arrays

    np.savez(out / f"{name_base}_psd.npz",
    freq=freq,
    psd=psd,
    psd_db=psd_dB
    )
    
    # export PSD plot
    fig,_ = PSD_plot(psd_dB, freq, title = "Welch's PSD")
    plt.savefig(out / f"{name_base}_periodogram.svg")
    plt.close(fig)
    
if __name__ == "__main__":
    main()