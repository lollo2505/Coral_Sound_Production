# Function Documentation
Small explanation of modules here!
## Module 1: wave_info
## Module 2: calibrate
## Module 3: pulse_detection
### hilbert_smooth()
#### Parameters
`data`:  
    one-dimensional **NumPy array** of amplitude values  
`window`:  
    Number of samples used to smooth the envelope curve as **int**      
#### Return
`smooth`:  
    smoothed envelope values as **NumPy array**  
#### Algorithm
<p align="left">
  <img src="../pics/algorithm_hilbert.png" width="200" height = "440">
</p>

This function is a wrapper function for calculating the envelope using the *Hilbert transform*. In addition, a smoothing window should be used to specify the number of samples over which a moving average is to be calculated. This calculation smooths the envelope. The larger the *window*, the smaller the local maxima of the envelope become.  

While studying acoustic data processing, I wondered why I had to apply a *Hilbert transform* to the data instead of simply using the absolute values of the raw amplitude values. The main problem with this approach is the zero-crossing of the amplitude values. Although the absolute value of 0 is still 0, the energy of the acoustic event at this sample point is not 0.  

A sine wave is the projection of a circular motion. If you imagine a circle and a point on that circle representing the amplitude, you will always see the same radius at that point, regardless of the position. The *Hilbert transform* incorporates the cosine into the calculation of the envelope values. The cosine describes the sine curve shifted by 90° in phase. This means that we obtain additional information about the amplitude, albeit shifted by 90° in phase. In geometry, this looks like a right-angled triangle. The hypotenuse represents the radius — in this case, the amplitude. This mathematical construct makes it possible to obtain an envelope value even when the current sample value is 0.  

<p align="left">
  <img src="../pics/circle_hilbert.png" width="500" height = "500">
</p>

### pulse_detection()
#### Parameters
`data`:  
    one-dimensional **NumPy array** of envelope values  
`trigger`:  
    pulse trigger threshold as a **float**   
`reset`:  
    pulse reset threshold as a **float**  
`sr`:  
    sample rate of the audio file in Hz as **int**  
`data_start`:   
    start time of an audio segment in the whole signal in seconds as **float**   
`distance`:  
minimal time distance between two peaks in seconds as **float**

#### Return
`df`:  
**pandas data frame** containing:   
* `start_s`: Timestamp of a pulse start in seconds  
* `mid_s`: Timestamp of the pulses mid in seconds  
* `end_s`: Timestamp of the pulse end in seconds  
* `peak_pos`: The index of the peak in the envelope array  
* `peak_env`: max. envelope of the peak  
* `time_peak`: timestamp of the peak envelope  
* `duration_s`: The duration of the pulse between start_s and end_s in seconds  

#### Algorithm
<p align="left">
  <img src="../pics/algorithm_pulse_detector.png" width="900" height = "740">
</p>

This function was developed to detect audio pulses in the Coral audio data based on a trigger and a reset value. This type of detection is known as a *Schmitt trigger*. In addition, a refraction time — referred to as *distance* — is required to specify the minimum time that must elapse between two envelope peaks. This is important because, after a sound pulse exceeds the threshold, the amplitude decays before it transitions into noise. If the refraction time were not taken into account, the algorithm would detect many pulses within a very short period of time that actually represent a single event.

## Module 4: welch_PSD
## Module 5: spectrogram