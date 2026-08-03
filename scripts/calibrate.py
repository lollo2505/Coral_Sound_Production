import soundfile as sf # read in .wav files
import numpy as np # vector/matrix calculation
from pathlib import Path # working with file paths
import argparse # command line arguments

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

def main():
    ###############################################
    # Command line arguments and Output directory #
    ###############################################
    parser = argparse.ArgumentParser()
    parser.add_argument("filepath", type = Path, help="Input WAV file")
    parser.add_argument("--dB", type= float, help = "calibration value hydrophone in decibels", required=True)
    parser.add_argument("--outdir", type= Path, default=Path.cwd(), help= "Output directory")
    args = parser.parse_args()

    args.outdir.mkdir(parents = True, exist_ok = True)

    #################
    # Run functions #
    #################

    # read in .wav file 
    data, sr = sf.read(args.filepath) 

    # extract file name of file path without .wav ending
    path_list = str(args.filepath).split("/")
    filename = path_list[len(path_list)-1]
    filename_list = filename.split(".")
    base_name = ".".join(filename_list[0:len(filename_list)-1])

    # data calibration
    calib_data = calibrate_hydrophone(data, args.dB)#

    # export as wav file 
    sf.write(args.outdir / f"calibrated_{base_name}.wav", calib_data, sr, subtype="PCM_16")

if __name__ == "__main__":
    main()