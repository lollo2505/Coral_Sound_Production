import wave_info as meta # metadata of sound file
import calibrate as calib # calibrate hydrophones
import welch_psd as welch # perform Welch PSD
import soundfile as sf # parse audio data
import numpy as np # vector / matrix calculation
from pathlib import Path # define directories
import matplotlib.pyplot as plt # plotting
import json # save metadata 
import argparse # command line arguments
import yaml # import config files

# Command line arguments and Output directory 
parser = argparse.ArgumentParser()
parser.add_argument("--config", type = str, required=True)
args = parser.parse_args()

# import config
with open(args.config, "r", encoding="utf-8") as file:
    config = yaml.safe_load(file)

# output folder
out = Path(config["output"]["outdir"])
out.mkdir(parents = True, exist_ok = True)

# restructuring path to wav file
path = config["input"]["indir"]
wav = config["input"]["wav"]
blank_file = Path(path) / wav

# basic metadata about sound files
blank_info = meta.wav_info(blank_file)

# sample name (sample type) extracted from data path
sample_name = blank_file.parts[-2].split("_")[-2]

# save sample metadata
with open(out / f"{sample_name}_info.json", "w") as f:
        json.dump(blank_info, f, indent=4)

# print metadata to stdout
for key, value in blank_info.items():
    print(f"{key}: {value}")

# sample rate of audio file
sr = blank_info["sample_rate"]

# calculate samples in each segment
segment_samples = int(sr * config["input"]["seg_duration"])

# stores PSD values for each segment but dB scaled
psd_list = []

# stores PSD values for each segment but dB scaled
psd_dB_list = [] 

# parse audio file
with sf.SoundFile(blank_file) as f:

    # skip first 5 minutes
    f.seek(sr * 300)
    
    # skip last 5 minutes
    while f.tell() < f.frames - sr * 300:

        # read in current segment
        current_seg = f.read(segment_samples)

        # stop iteration if there are less samples in a segment 
        if len(current_seg) < segment_samples:
            break
        
        # calibrate the audio data 
        current_calib = calib.calibrate_hydrophone(
            data=current_seg,
            calib=config["input"]["calib"]
        )
        
        # calculate Welch PSD
        freq, psd, psd_db = welch.welch_PSD(
            data=current_calib,
            sr=sr,
            ws=config["input"]["window"],
            overlap=config["input"]["overlap"]
        )

        psd_list.append(psd)
        psd_dB_list.append(psd_db)
        
# transform from list to array 
psd_array = np.array(psd_list)
psd_dB_array = np.array(psd_dB_list)

# PSD plot
welch.PSD_plot(psd_result=psd_dB_array, freq=freq)
plt.savefig(out / f"{sample_name}_psd_plot.svg")
plt.show()

# export PSD results as numpy arrays
np.savez(out / f"{sample_name}_psd.npz",
freq=freq,
psd=psd_array,
psd_db=psd_dB_array
)