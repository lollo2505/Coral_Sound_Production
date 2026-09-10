import argparse # command line arguments
import yaml # config files
from pathlib import Path # Path Search
import pulse_detection as pulse # pulse detection function
import calibrate as calib # calibrate audio signal
import spectrogram as spec
import soundfile as sf # read in sound data 
import pandas as pd # data frames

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
            current_env = pulse.hilbert_smooth(data = current_filtered, 
                                            window = hilbert_ws) 

            # pulse detection
            current_pulse = pulse.pulse_detection(data = current_env, 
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
    df = pd.concat(list_segments, ignore_index=True)
    return(df)

# Command line arguments  
parser = argparse.ArgumentParser()
parser.add_argument("--config", type = str, required=True)
args = parser.parse_args()

# import config
with open(args.config, "r", encoding="utf-8") as file:
    config = yaml.safe_load(file)

# output folder
out = Path(config["output"]["outdir"])
out.mkdir(parents = True, exist_ok = True)


# read in .wav paths
folder = Path(config["input"]["indir"])

# check if it's a single file or a directory
files = []
if folder.is_dir():
    files = list(folder.glob("*.wav"))
else:
    files.append(folder)

# pulse detection results in dictionary per soundfile key (only base name)
df_dict = {}
for i in range(len(files)):
    df = pulse_df(file = files[i], 
                  sr = config["input"]["sr"], 
                  start=config["input"]["start"], 
                  stop=config["input"]["stop"], 
                  trigger=config["input"]["trigger"], 
                  reset=config["input"]["reset"], 
                  distance=config["input"]["distance"],
                  hilbert_ws = config["input"]["hilbert_ws"], 
                  filter_cut = config["input"]["cutoff"])
    df_dict[files[i].parts[-1]] = df

# store pulse data frames of each sample in output directory
for key, item in df_dict.items():
    base_name = key.split(".wav")[0]
    item.to_csv(f"{out}/{base_name}_pulses.tsv", sep = "\t", index=False)