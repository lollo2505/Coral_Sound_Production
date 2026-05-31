import soundfile as sf # read in .wav files
import numpy as np # vector/matrix calculation
import matplotlib.pyplot as plt # basic plots
from pathlib import Path # working with file paths
import argparse # command line arguments
import json # export dictionaries

#############
# functions #
#############
def wav_info(wav_path: Path):
    """
    Return information of a .wav file without reading the whole sound file

    Parameters: 
    -----------
    wav_path: path to a .wav file
    """

    with sf.SoundFile(wav_path) as f:
        meta = {"name": Path(wav_path).name,
                "sample_rate": f.samplerate,
                "channels": f.channels,
                "samples": len(f), 
                "duration_s": len(f)/f.samplerate,
                "format": f.format,
                "format_stype": f.subtype
        }
    return meta

def wave_plot(soundfile: np.ndarray, sample_rate: int):
    """
    save a wave plot of given sound file 

    Parameters:
    -----------
    soundfile: wav file read in as np array
    sample_rate: sample rate of a soundfile 
    """
    step = max(1, len(soundfile) // 100_000)  # max ~100k points

    soundfile_ds = soundfile[::step]

    time = np.arange(len(soundfile_ds)) * step / sample_rate

    plt.plot(time, soundfile_ds)
    plt.xlabel("time (s)")
    plt.ylabel("Amplitude (not calibrated)")

def main():
    ###############################################
    # Command line arguments and Output directory #
    ###############################################
    parser = argparse.ArgumentParser()
    parser.add_argument("filepath", type = Path, help="Input WAV file")
    parser.add_argument("--outdir", type= Path, default=Path.cwd(), help= "Output directory")
    args = parser.parse_args()

    args.outdir.mkdir(parents = True, exist_ok = True)
    #################
    # Run functions #
    #################

    # metadata on terminal 
    info = wav_info(args.filepath)
    print(info)

    # extract base name of file for better named output files
    name_list = info["name"].split(".")
    name_base = name_list[0] + "." + name_list[1]

    # export metadata 
    with open(args.outdir / f"{name_base}_info.json", "w") as f:
        json.dump(info, f, indent=4)

    # read in .wav file 
    data, sr = sf.read(args.filepath) 

    # export wave plot
    wave_plot(data, sr)
    plt.savefig(args.outdir / f"{name_base}_waveplot.svg")
    plt.show()

if __name__ == "__main__":
    main()