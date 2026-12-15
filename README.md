# Coral Sound Production

## Introduction
Tropical coral reefs form highly diverse ecosystems in which complex soundscapes emerge due to the variety of organisms interacting there. Since communication is only one aspect of sound production, physiological processes such as photosynthesis also generate sounds. However, it is unclear whether the coral metaorganism itself can produce sounds that might contribute to the soundscape of a coral reef, through what mechanisms these sounds might arise, and whether there are possibly species-specific types of sounds. Using an acoustic data analysis approach, three isolated coral species that differed greatly in morphology were studied under controlled laboratory conditions to identify coral-associated acoustic signals. In addition, sound recordings were made both during the day and at night to account for light intensity and possible diurnal influences. It was found that two of the corals, the stony coral \textit{Duncanopsammia axifuga} and the soft coral \textit{Xenia umbellata} generated significant sounds in their environment. Furthermore, the signals associated with \textit{D. axifuga} were characterized at the spectral level by broadband sounds and higher peak frequencies in both day and night recordings, whereas \textit{X. umbellata} exhibited narrowband signals with low peak frequencies during the day, which shifted to broadband signals at night. The results showed that corals can produce acoustic signals and that their spectral characteristics varied depending on the coral species, which may be attributed to morphological differences and varying activity patterns. Further research is needed to find evidence of the various possible sound sources in corals. If it is possible to distinguish between sound types not only based on their cause but also among different coral species, while also taking physiological parameters into account, the analysis of acoustic data may, in the future, contribute to a non-invasive approach for monitoring coral abundance and health.

## Experimental Design 
This study includes the two stony corals *Duncanopsammia axifuga* and *Stylophora pistillata*, as well as the pulsating soft coral *Xenia umbellata*. Due to the varying polyp sizes and the pulsating behavior of *Xenia*, potential acoustic events caused by movements or the release of supersaturated oxygen bubbles during photosynthesis can be taken into account. To determine whether corals emit sounds, two types of controls were used to distinguish them from background noise. First, we used a blank control, which is an empty aquarium. The “dead” control is a dead coral fragment placed in the aquarium.

To analyze potential sound production, fragments of the coral under study and the controls were recorded using two SoundTraps at a sampling rate of 192 kHz, which allows for the capture of ultrasonic frequencies up to 96 kHz. The first SoundTrap was placed about 5 cm away from the coral. The second SoundTrap was placed about 30 cm away from the coral so that this sound trap could be used as a control recording, for which lower amplitude values were expected.

The recordings for each sample took about one hour per sample. There were 14 experiments in total; in 7 experiments, the corals were recorded during the day in daylight, and in the other 7 experiments, the corals were recorded at night in darkness.

<p align="left">
  <img src="pics/experimental_design.png" height = "600" width="800">
</p>

<p align="left">
  <img src="pics/duncan_exp_design.jpeg" height = "600" width="800">
</p>

## Analysis of the Coral Sound Data
### Workflow 
To analyze the recorded data, I first examined the recordings for changes in amplitude and spectrograms to get an overview of the data. To do this, I used the audio editing program **Audacity** to synchronize the signals from SoundTrap 1 and 2 in order to determine exact overlap times. A tap on the aquarium wall near the coral sampling sites served as a reference for the synchronization.  

The audio files were then imported into **Python** scripts, where audio pulses were detected based on amplitude parameters that had been estimated during the previous analysis in Audacity. The detected sounds were then filtered, in cases where pulses matched between SoundTrap 1 and SoundTrap 2, to retain only potential biological audio events. At the statistical level, the matching pulses were used to calculate the pulse rates per sample type and under different daylight conditions; statistical tests were used to identify significant changes in pulse rate among the corals.  

The audio events were also analyzed for their spectral characteristics using Welch’s PSD to determine the energy within discrete frequency bands of a sound. In addition, principal component analysis and clustering were performed on the pulses under investigation to identify different sound types as well as differences between the sample types. The spectral composition was statistically validated using the BETADISPER and PERMANOVA approaches.

<p align="left">
  <img src="pics/workflow.jpeg" width="800" height = "500">
</p>

## Usage
To run the provided python scripts, it is recommended to install Conda to handle needed python libraries. For the package management in R scripts, no environment was provided.  
First all WAV-files needed to be presynchronized using Audacity. Then acoustic events were detected using `detection_main.py` for each directory containing all synchronized WAV-files of a recording day. After that the resulting tables of detected pulses were processed using `pulse_alignment.py`. Therefore the pulses between ST1 and ST2 were aligned to define possible biological acoustic events. Pulse rate analysis was done using `pulse_rate.R` to calculate the pulse rates of the recordings and `pulse_rate_regression.Rmd` was used for Tweedie-Regression Analysis of group differences between sample types. The script `quality_control.R` was used to analyze differences between colonies within a coral species. `pulse_rate_plots.R` creates plots for pulse rate analysis. The Python notebook `spectral_analysis.ipynb` was used for explorative spectral composition analysis. `permanova.R` was used for statistical testing of spectral composition. The scripts for pulse detection and pulse alignment needed configuration files to set certain parameter for the analysis. Details are in [configs](configs/).

## Project Structure
```text
Coral_Sound_Production/
├── configs/            # Configuration Files for Python Scripts and Conda
├── data/               # Metadata on Experiments, Results Tables & Visualizations
├── pics/               # Images for the Project docs & README
└── scripts/            # Python Scripts
```

## Software
| Software | Version | Reference |
|:--------:|:-------:|:---------:|
| Audacity | 3.4.2 | https://www.audacityteam.org/ |
| conda | 24.11.3 | https://anaconda.org/ |
| mamba | 1.5.9 | https://github.com/mamba-org/mamba.git |
| Python | 3.12.6 | https://www.python.org/ |
| hdbscan          | 0.8.44  | https://pypi.org/project/hdbscan/ |
| matplotlib      | 3.10.9  | https://matplotlib.org/ |
| numpy            | 2.4.6   | https://numpy.org/ |
| pandas           | 3.0.3   | https://pandas.pydata.org/ |
| pysoundfile      | 0.13.1  | https://pypi.org/project/soundfile/ |
| pyyaml           | 6.0.3   | https://pypi.org/project/PyYAML/ |
| scikit-bio       | 0.7.4   | https://scikit.bio/ |
| scikit-learn     | 1.9.0   | https://scikit-learn.org/ |
| scikit-posthocs  | 0.16.1  | https://pypi.org/project/scikit-posthocs/ |
| scipy            | 1.17.1  | https://scipy.org/ |
| seaborn          | 0.13.2  | https://seaborn.pydata.org/ |
| seaborn-base     | 0.13.2  | https://seaborn.pydata.org/ |
| statsmodels      | 0.14.6  | https://www.statsmodels.org/ |
| umap-learn       | 0.5.12  | https://umap-learn.readthedocs.io/ |
| R | 4.6.0 | https://www.r-project.org/ |
| car | 3.1-5 | https://cran.r-project.org/web/packages/car/index.html |
| DHARMa | 0.5.0 | https://cran.r-project.org/web/packages/DHARMa/vignettes/DHARMa.html |
| emmeans | 2.0.3 | https://cran.r-project.org/web/packages/emmeans/index.html |
| ggplot2 | 4.0.3 | https://ggplot2.tidyverse.org/ |
| ggtext | 0.1.2 | https://wilkelab.org/ggtext/ |
| glmmTMB | 1.1.15.2 | https://github.com/glmmTMB/glmmTMB |
| lme4 | 2.0-1 | https://cran.r-project.org/web/packages/lme4/index.html |
| lmerTest | 3.2.1 | https://cran.r-project.org/web/packages/lmerTest/index.html |
| multcomp | 1.4-32 | https://cran.r-project.org/web/packages/multcomp/index.html |
| patchwork | 1.3.2 | https://patchwork.data-imaginist.com/ |
| tidyverse | 2.0.0 | https://tidyverse.org/ |
| tweedie | 3.1.0 | https://cran.r-project.org/web/packages/tweedie/index.html |
| vegan | 2.7-5 | https://vegandevs.github.io/vegan/index.html |
