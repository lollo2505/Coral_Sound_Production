# Coral Sound Production

## Introduction
Coral reefs are species-rich ecosystems in which corals interact with other organisms and their microbial symbionts through chemical and physical signals. Corals can also distinguish between their own tissue and foreign tissue, which often triggers defensive responses — such as overgrowth — in competitive situations. Corals appear to be able to detect the presence of other organisms even without direct contact and to respond by altering their physiological activity. Since the mechanisms underlying these contactless interactions are not yet fully understood, bioacoustic stimuli may play a role in addition to chemical signals.  

Underwater sound travels at about 1,500 m/s, which is significantly faster than sound in air, and can therefore carry information over greater distances. It consists of sound pressure — which is typically measured by hydrophones — and particle motion, which provides additional directional information. In many marine invertebrates, the perception of acoustic stimuli is primarily associated with mechanosensitive, ciliated sensory cells that respond to particle movements. The soundscape of coral reefs influences the orientation and settlement of various organisms, including fish and coral larvae. While the importance of sound in larval settlement is well documented, the perception of sound by adult corals remains unclear. Although studies on jellyfish show that acoustic stress can damage ciliated sensory structures, they do not allow for a clear conclusion about the underlying stimulus.  

This study fills a research gap regarding the potential sound production of adult corals by investigating whether corals generate measurable and characteristic acoustic signals. To this end, various coral species with different morphological and physiological characteristics are analyzed under controlled daytime and nighttime conditions. The results are expected to provide initial indications as to whether acoustic signals are associated with specific coral species, biological processes, or times of day, and whether they could be used in the future for noninvasive coral monitoring.

## Experimental Design 
This study includes the two stony corals *Duncanopsammia axifuga* and *Stylophora pistillata*, as well as the pulsating soft coral *Xenia umbellata*. Due to the varying polyp sizes and the pulsating behavior of *Xenia*, potential acoustic events caused by movements or the release of supersaturated oxygen bubbles during photosynthesis can be taken into account. To determine whether corals emit sounds, two types of controls were used to distinguish them from background noise. First, we used a blank control, which is an empty aquarium. The “dead” control is a dead coral fragment placed in the aquarium.

To analyze potential sound production, fragments of the coral under study and the controls were recorded using two sound traps at a sampling rate of 192 kHz, which allows for the capture of ultrasonic frequencies up to 96 kHz. The first sound trap was placed about 5 cm away from the coral. The second sound trap was placed about 30 cm away from the coral so that this sound trap could be used as a control recording, for which lower amplitude values were expected.

The recordings for each sample took about one hour per sample. There were 14 experiments in total; in 7 experiments, the corals were recorded during the day in daylight, and in the other 7 experiments, the corals were recorded at night in darkness.

<p align="left">
  <img src="pics/experimental_design.png" height = "600" width="800">
</p>

<p align="left">
  <img src="pics/duncan_exp_design.jpeg" height = "600" width="800">
</p>

## Analysis of the Coral Sound Data
### Workflow 
To analyze the recorded data, I first examined the recordings for changes in amplitude and spectrograms to get an overview of the data. To do this, I used the audio editing program **Audacity** to synchronize the signals from Soundtrap 1 and 2 in order to determine exact overlap times. A tap on the aquarium wall near the coral sampling sites served as a reference for the synchronization.  

The audio files were then imported into **Python** scripts, where audio pulses were detected based on amplitude parameters that had been estimated during the previous analysis in Audacity. The detected sounds were then filtered—in cases where pulses matched between Soundtrap 1 and Soundtrap 2—to retain only potential biological audio events. At the statistical level, the matching pulses were used to calculate the pulse rates per sample type and under different daylight conditions; statistical tests were used to identify significant changes in pulse rate among the corals.  

The audio events were also analyzed for their spectral properties using Welch's PSD to determine the energy within discrete frequency bands of a sound. In addition, spectrograms of the impulses were generated. The spectral information of the sounds was used to systematically identify patterns within the dataset using common dimension reduction and clustering methods.  

For more information, see the [documentation]("docs/") on Python functions and data science approaches.

<p align="left">
  <img src="pics/workflow_minimal.png" width="800" height = "600">
</p>

### Workflow in Detail
<p align="left">
  <img src="pics/workflow.png" width="800" height = "480">
</p>

## Usage
This section describes how and for what purpose the scripts are used once the analysis is apparently complete :)

## Project Structure
```text
Coral_Sound_Production/
├── configs/            # Configuration Files for Python Scripts
├── data/               # Metadata on Experiments, Results Tables & Visualizations
├── docs/               # Documentation of Code & Data Analysis Strategy
├── env/                # Export Information for the Conda Environment
├── pics/               # Images for the Project docs & README
└── scripts/            # Python Scripts
```

## Software
| Software | Version | Reference |
|:--------:|:-------:|:---------:|
| Audacity | 3.4.2 | https://www.audacityteam.org/ |
| conda | 24.11.3 | https://anaconda.org/ |
| mamba | 1.5.9 | https://github.com/mamba-org/mamba.git |
| matplotlib | 3.9.2 | https://matplotlib.org | 
| numpy | 2.1.3 | https://numpy.org |
| pandas | 3.0.3 | https://pandas.pydata.org/ | 
| Python | 3.12.6 | https://www.python.org/ |
| scikit-learn | 1.9.0 | https://scikit-learn.org/stable/ |
| scikit-posthocs | 0.16.1 | https://pypi.org/project/scikit-posthocs/ |
| scipy | 1.17.1 | https://scipy.org/ |
| seaborn | 0.13.2 | https://seaborn.pydata.org/ |
| soundfile | 0.13.1 | https://github.com/bastibe/python-soundfile | 
| umap-learn | 0.16.1 | https://pypi.org/project/umap-learn/ |