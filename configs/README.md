# Conda Environment
To use the python scripts on your local computer, you can install an environment manager that provides the packages I used to develop the analysis in Python. I used the **miniforge3** manager, which is maintained by the [conda-forge community](https://conda-forge.org/). In my case, miniforge3 includes conda (v24.11.3) and mamba (v1.5.9). To install miniforge3, you can use these [installation instructions](https://github.com/conda-forge/miniforge.git). 

You can set up the same packages I used for the analysis with the following command:  
```bash
mamba env create -f path/to/coral_audio.yaml
```

You can activate the environment with the following command:  
```bash
mamba activate coral_audio
```

# Configuration files
Using the `detection_main.py` script, you can detect audio pulses in the provided Coral Audio data with the help of a corresponding configuration file. If all audio files for a specific day are located in a single directory, you can simply select that directory as the input directory in the configuration. Note that the filenames of the audio data must follow the same pattern:  

```text
path/to/audio/{soundtrap}_{sample}_{genotype}_{condition}.wav
```
Possible values for each wildcard: 
wildcard| | | | | |
|:---------:|:---:|:---:|:---:|:---:|:---:|
| **soundtrap** | st1 | st2 | | | |
| **sample** | blank | control | dunca | stylo | xenia |
| **genotype** | a | b | c | nothing in case of control or blank | |
| **condition** | light | dark | | | |


Arguments in the configuration file:   
| config arguments | data type | description |
|:----------------:|:---------:|:-----------:|
| indir | string | path to an audio file / audio directory |
| outdir | string | path to output directory |
| sr    | int   | sample rate of the recording |
| trigger | float | raw amplitude threshold of pulse detection | 
| reset | float | raw amplitude threshold to define the end of a pulse |
| distance | float | minimal distance between 2 sound events in sec |
| cutoff | float | cut-off frequency for High-Pass Filter
| trial | int | day of reecording to find read in times automatically |

You can use the following command if:

1. You have installed your conda environment,
2. You have activated it,
3. You have prepared all the data with the appropriate file paths,
4. You have filled in the configuration data according to your file structure  
  
with the following command: 
```bash
python path/to/detection_main.py --config path/to/pulse_config.yaml
```