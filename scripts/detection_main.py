import argparse # command line arguments
import yaml # config files
from pathlib import Path # Path Search
import pulse_detection as pulse
import pandas as pd # data frames
import time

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

# read in times for each file
read_ins = pd.read_csv("/home/leon/Coral_Sound_Production/data/metadata/sample_read_time.csv", sep = ",")
read_ins

# all starting points and end points in a list
starts = []
stops = []

for i in range(len(files)):
    # groups in the file names 
    file_name_list = files[i].parts[-1].split("_")

    # check if there are subgroups like stylo a or stylo c
    # extract sample base name of file (like blank, stylo_a...) 
    if len(file_name_list) < 4:
        sample_base = "_".join(files[i].parts[-1].split("_")[1:2])
    else:
        sample_base = "_".join(files[i].parts[-1].split("_")[1:3])

    # sound trap of the current file
    current_st = files[i].parts[-1][2]

    # data subset of start and stop times of the file
    current_times = read_ins.loc[(read_ins["sample"].str.contains(sample_base))
                       & (read_ins["st"] == int(current_st))
                       & (read_ins["Trial"] == config["input"]["trial"]), ["Start_left", "Stop_right"]]
    starts.append(int(current_times.iloc[0,0]))
    stops.append(int(current_times.iloc[0,1]))

# pulse detection results in dictionary per soundfile key (only base name)
df_dict = {}
for i in range(len(files)):
    time_start = time.perf_counter()
    print(f"Current File: {files[i].parts[-1]} of {files[0].parts[-3]}\n")
    df = pulse.pulse_df(file = files[i], 
                  sr = config["input"]["sr"], 
                  start=starts[i], 
                  stop=stops[i], 
                  trigger=config["input"]["trigger"], 
                  reset=config["input"]["reset"], 
                  distance=config["input"]["distance"],
                  hilbert_ws = config["input"]["hilbert_ws"], 
                  filter_cut = config["input"]["cutoff"])
    df_dict[files[i].parts[-1]] = df
    time_end = time.perf_counter()
    print(f"Pulse detection in {files[i].parts[-1]}: {time_end - time_start:.8f} seconds\n")

# store pulse data frames of each sample in output directory
for key, item in df_dict.items():
    base_name = key.split(".wav")[0]
    item.to_csv(f"{out}/{base_name}_pulses.tsv", sep = "\t", index=False)