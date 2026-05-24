# Scripts for Analyzing Coral Sound Data
Depending on the workflow defined for data analysis, several scripts are required. The scripts contain functions for processing audio data and can be run independently. You must install all required libraries. 

## Exporting Audio File Metadata
The **wav_info.py** script exports basic metadata about the audio files, such as the sample rate, the number of channels, the file duration, and the format. The script also generates simple waveform graphs of the audio signal to provide a quick overview of the data. The metadata is exported in JSON format, and the graphs as SVG files. Use the following command:  

```bash
python3 wav_info.py path/to/audio.wav [--outdir output/directory]
```
* **--outdir** &rarr; optional output directory for metadata and plots 

## Splitting Audio Files into Smaller Segments
The **cut.py** script takes an audio file and splits it into smaller fragments. This is a utility script I used to cut blank control recordings into smaller segments in order to calculate the Welch PSD, determine a frequency band for filtering the Coral audio files, and reduce the computational load. This script is not required for the final data analysis, as control recordings are available for every day. To run this script, you must provide a configuration file in .yaml format. Details can be found at [configs/](../configs/). You can run the script with the following command: 
 
```bash
python3 cut.py --config path/to/cut_config.yaml
```
* **--config** &rarr; configuration file

## Calibration of Audio Files
The audio data recorded by two hydrophones must be calibrated to convert the amplitude values into actual sound pressure in uPa. The **calibrate.py** script was written for this purpose. The calibrated audio signal is exported in .wav format within this script. You can run this script in the terminal using the following command: 

```bash
python3 calibration.py path/to/audio.wav --dB value [--outdir output/directory]
```
* **--dB** &rarr; calibration value of the hydrophone as a float value
* **--outdir** &rarr; optional output directory for calibrated audio file 