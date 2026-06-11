# Conda Environment
To use the scripts on your local computer, you can install an environment manager that provides the packages I used to develop the analysis in Python. I used the **miniforge3** manager, which is maintained by the [conda-forge community](https://conda-forge.org/). In my case, miniforge3 includes conda (v24.11.3) and mamba (v1.5.9). To install miniforge3, you can use these [installation instructions](https://github.com/conda-forge/miniforge.git). 

You can set up the same packages I used for the analysis with the following command:  
```bash
mamba env create -f path/to/coral_audio.yaml
```

You can activate the environment with the following command:  
```bash
mamba activate coral_audio
```