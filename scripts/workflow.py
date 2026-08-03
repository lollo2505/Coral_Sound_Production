import wave_info as meta
import pulse_detection as pulse
import calibrate as calib
import welch_psd as welch
import spectrogram as spec 
import soundfile as sf
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
import json
import gc

folder = Path('/home/leon/Dokumente/coral_sounds/data/Day2/ST1/') # directory of hydrophone 1
files = list(folder.glob("*/*.wav")) # all wav files
outdir = Path("/home/leon/Coral_Sound_Production/results/day2/pulses/" + files[0].parts[-3]) # dir to store results
outdir.mkdir(parents=True, exist_ok=True)

# Analysis over alle .wav files of ST1
for i in range(len(files)):

    # create subdirectories for each coral and pulse envelope plots and spectrograms
    dir_current_coral_envelope = outdir / f"{files[i].parts[-2]}/envelope_plots"
    dir_current_coral_envelope.mkdir(parents=True, exist_ok=True)

    dir_current_coral_spectro = outdir / f"{files[i].parts[-2]}/spectorgrams"
    dir_current_coral_spectro.mkdir(parents=True, exist_ok=True)

    '''
    1. read in audio files (cut off first and last 5 minutes)
    2. calculate 1 minute segments of the whole audio file

        data, sr = sf.read(files[i], start = (192000 * 300), stop = -(192000 * 300) )
    n_samples = data.size # number of samples in the audio file
    seg_duration = 60.0 #  duration of an audio segment in seconds
    samples_per_seg = int(sr *seg_duration) # number of samples per segment
    n_segments = n_samples // samples_per_seg # number of segments in whole audio file
    '''

    
    # export metadata 
    info = meta.wav_info(files[i])
    with open(outdir / f"{files[i].parts[-2]}/_{files[i].parts[-2]}_info.json", "w") as f:
        json.dump(info, f, indent=4)

    # export wave plot
    #meta.wave_plot(data, sr)
    #plt.savefig(outdir / f"{files[i].parts[-2]}/_{files[i].parts[-2]}_waveplot.svg")
    #plt.close()

    '''
    for each segment of audiofile i:
    1. subset the audio data to the current segment
    2. calculate the amplitude envelope for the segment for each msec
    3. detect pulses with a given threshold and append information about pulse to the segment list
    4. merge all pulses of a segment to a data frame
    '''

    list_segments = [] # stores pulses of each segment as data frame 
    # sample rate of audio file
    sr = info["sample_rate"]

    # calculate samples in each segment
    segment_samples = int(sr * 60.0)

    # parse audio file
    with sf.SoundFile(files[i]) as f:

        # skip first 5 minutes
        f.seek(sr * 300)
        
        # skip last 5 minutes
        while f.tell() < f.frames - sr * 300:

            # read in current segment
            current_seg = f.read(segment_samples)

            # stop iteration if there are less samples in a segment 
            if len(current_seg) < segment_samples:
                break
    
            # filter frequencies (< 1kHz + 31 kHz > segment > 33 kHz)
            current_filter = spec.frequency_cutoff(data= current_seg, frequency=1000, sr = sr, nperseg=1024, noverlap = 0.75, bandstop=False)

            current_filter = spec.frequency_cutoff(data= current_filter, frequency=[32400, 33200], sr = sr, nperseg=1024, noverlap = 0.75, bandstop=False)

            # envelope calculation
            current_env = pulse.hilbert_smooth(data = current_filter, 
                                        window = 1024) 
        
            # pulse detection
            current_pulse = pulse.pulse_detection(data = current_env, 
                                            trigger = np.max(current_env)*0.8, 
                                            reset = np.max(current_env)*0.7, 
                                            sr = sr, 
                                            data_start = seg_duration)
        
            # append segment values to list and store a new column with the current segment number
            list_segments.append(current_pulse)
            list_segments[y]["segment"] = np.full(len(list_segments[y]), y)

    df_all = pd.concat(list_segments, ignore_index=True)
    df_all.to_csv(outdir / f"{files[i].parts[-2]}/pulse_table.tsv", sep = "\t")

    print(df_all[["start_s", "end_s"]].assign(dur = df_all["end_s"] - df_all["start_s"]).sort_values("dur", ascending=False).head(10))

    '''
    over all detected pulses in data frame of a coral:
    1. subset audio file to the current peak with offset left and right of the pulse (half the pulse length)
    2. filter frequencies less than 1000 Hz (High Pass Filtering)
    3. calculate the Envelope of the pulse signal with 5 samples window smoothening 
    4. Envelope plot of the given pulse
    5. calibrate the audio signal from amplitude to dB
    6. calculate PSD values to set a good frequency cutoff for the spectrogram
    7. spectrogram of each pulse 
    '''
    for x in range(len(df_all)):
        dif = (df_all.loc[x,"end_s"] - df_all.loc[x,"start_s"]) / 2
        start = df_all.loc[x,"start_s"] - dif
        stop = df_all.loc[x,"end_s"] + dif
        start_samp = max(0, int(sr * start))
        stop_samp = min(len(data), int(sr * stop))

        data_peaki = data[start_samp:(stop_samp+1)]

        current_filter = spec.frequency_cutoff(data = data_peaki, 
                                  frequency = 1000, 
                                  sr= sr,
                                  nperseg = data_peaki.size // 8,
                                  noverlap = data_peaki.size // 16)
        
        current_env = pulse.hilbert_smooth(current_filter, window = 5) 
    
        # envelope plots
        fig2, _ = spec.envelope_plot(data = current_env, 
                            sr = sr, 
                            title = f"{files[i].parts[-2]}: pulse {x+1}", 
                            trigger = 0.002, 
                            reset = 0.001)
        
        
        # export wave plot
        fig2.savefig(dir_current_coral_envelope / f"{files[i].parts[-2]}_pulse_{x+1}.svg")
        plt.close(fig2)


        data_calib_i = calib.calibrate_hydrophone(data= current_filter, calib = -176.6)
        
        freq, psd, psd_dB = welch.welch_PSD(data= data_calib_i, 
                                sr = sr, 
                                ws = 0.001, 
                                overlap = 0.5)
        
        print(f"Größe von data_peaki: {data_peaki.size}\nGröße von curent_filter: {current_filter.size}")
        
        # spectrograms
        nperseg = current_filter.size // 16
        fig3, _ = spec.pulse_spectrogram(data = current_filter, 
                            sr = sr, 
                            psd = psd_dB, 
                            freq = freq, 
                            title = f"{files[i].parts[-2]}: pulse {x+1}",
                            nseg = nperseg)
        
        fig3.savefig(dir_current_coral_spectro / f"{files[i].parts[-2]}_pulse_{x+1}.svg")
        plt.close(fig3)

    del data
    gc.collect()