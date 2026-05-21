import librosa
import librosa.display
import IPython.display as ipd
import matplotlib.pyplot as plt
import numpy as np

def calibrate_hydrophone(data, calib):
    """
    calibration of audio signals detected by hydrophones
    converting amplitude to real sound pressure in (μPa)

    Parameters: 
    -----------
    data: audio signal -> numpy array
    calib: calibration factor in db re FS/μPa -> float
    """
    
    calib = 1 / (10 ** (calib / 20))
    data_calib = data * calib

    return data_calib

# calibration value -176.6 dB
st1_d2 = "/home/leon/Dokumente/coral_sounds/data/Day2/ST1/(1)240725_st1_stylo_a_light/5107.240725095958.wav"
stylo_st1, sr = librosa.load(st1_d2, mono = True, duration = 300)#, sr = None)
print(f"duration of 1 sample {1/sr * 1000: .6f} ms")

stylo_calib = calibrate_hydrophone(stylo_st1, -176.6)

FRAME_SIZE = 2048
HOP_SIZE = 512

stft = librosa.stft(stylo_calib, n_fft=FRAME_SIZE, hop_length=HOP_SIZE)

def plot_spectrogram(Y, sr, hop_length, y_axis="linear"):
    plt.figure(figsize=(25, 10))
    librosa.display.specshow(Y, 
                             sr=sr, 
                             hop_length=hop_length, 
                             x_axis="time", 
                             y_axis=y_axis)
    plt.colorbar(format="%+2.f")

Y_log_scale = librosa.power_to_db(np.abs(stft) **2 )

p = plot_spectrogram(Y_log_scale, sr, HOP_SIZE)

plt.savefig("test.png")