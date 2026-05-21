####################
# import libraries # 
####################
import argparse # command line arguments
import yaml # import config files
from pathlib import Path # working with file paths
import soundfile as sf # working with .wav files

##########################
# command line arguments #
##########################
parser = argparse.ArgumentParser()
parser.add_argument("--config", type = str, required=True)
args = parser.parse_args()

#################
# import config #
#################
with open(args.config, "r", encoding="utf-8") as file:
    config = yaml.safe_load(file)

#####################
# read in .wav file #
#####################

# restructuring path to wav file
path = config["input"]["indir"]
wav = config["input"]["wav"]
full_path = Path(path) / wav

data, sr = sf.read(full_path) # read in

# output folder
out = Path(config["output"]["outdir"])
out.mkdir(parents = True, exist_ok = True)

################################
# cut the ends of the wav file #
################################
duration = 1/sr * len(data) # duration of the sound file
start = int(config["input"]["start"] * sr) # number of samples to cut on the start
stop = int((duration - config["input"]["stop"]) * sr) # number of samples to before cutting on the end

data_cut = data[start:stop] # cut wav file

#########################
# snippets of wav files #
#########################

# number of possible snippets
snip_n = int((1 /sr * len(data_cut)) / config["input"]["window"])

# list of snippet files
snip_list = []

# length of each snippet
window = int(config["input"]["window"]* sr)

# building a list of all possible snippets of a given window length
for starts in range(0, len(data_cut), window):
    stops = starts + window
    snip_list.append(data_cut[starts:stops])

#################
# save snippets #
#################

for i in range(len(snip_list)):
    sf.write(out / f"blank_snippet_{i:03d}.wav", snip_list[i], sr)
