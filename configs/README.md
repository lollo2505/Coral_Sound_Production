# Configuration files
Some scripts in Coral Audio Analysis require a configuration file. You will find a corresponding configuration file for each of these scripts in this directory. For information on how to run these scripts, see the [scripts/](../scripts/) directory.  

| script | config | usage |
|:------:|:------:|:-----:|
| cut.py | cut_config.yaml | generate smaller segments of an large audio file |
| welch_psd.py | psd_config.yaml | perform Welch Power Spectral Density on a calibrated audio file |
| pulse_detection.py | pulse_config.yaml | detect possible coral pulses in an audio file | 

| config arguments | data type | description |
|:----------------:|:---------:|:-----------:|
| indir | string | path to an audio file |
| wav | string | name of an audio file |
| start | integer | seconds at the beginning of an audio file |
| stop | integer | seconds at the end of an audio file |
| window, ws | integer, float | window size of an audio file / envelope in seconds | 
| overlap | float | percentage of overlapping windows between 0 and 1 |
| seg_duration | float | duration of an audio file segment in seconds | 
| freq | int | Cut off freqeuncy for High Pass filtering in Hertz |
| trigger | float | amplitude threshold of pulse detection | 
| reset | float | amplitude threshold to define the end of a pulse |