from pathlib import Path
import numpy as np
import pandas as pd
import re
import argparse
import yaml

def matching_pulses(st1, st2, threshold):
    '''
    Find time matches between audio pulses
    
    st1: numpy array of time stamps
    st2: numpy array of time stamps to compare
    threshold: highest accepted differences in time stamp (seconds)

    returns index_pairs: List of matching tuples: (index ST1, index ST2) 
    '''
    # if there were no pulses found in a data set
    if st1.size == 0 or st2.size == 0:
        return []

    else:     
        diff_mat = np.abs(st1[:, None] - st2[None, :]) # matrix: time stamps in ST1 = rows and ST2 = cols --> calculate pairwise differnces
        index_pairs = [None] * len(st1) # max length of matching fields cannot be longer then all pulses in ST1
        used_st2 = np.zeros(len(st2), dtype = bool) # storing the index of a pulse in ST2; true if there was a match 

        for i in range(len(st1)):
            diffs = diff_mat[i, :].copy() # take a new pulse difference
            diffs[used_st2] = np.inf # set already used differences to infinity so they were not considered

            y = np.argmin(diffs) # find the smallest difference for ST1 pulse i 

            if diffs[y] <= threshold: # is the time differnce small enough? 
                index_pairs[i] = (i, int(y)) # index in ST1 and ST2 for a match stored in a tuple
                used_st2[y] = True # set the index of ST2 to True so it cant be used in the next round

            else: 
                index_pairs[i] = (i, None) # else there is no match for a pulse in ST1

    return index_pairs

def df_to_matches(st1, st2, matches):
    '''
    Subset data frames to only matching pulses

    st1: Data Frame of ST1
    st2: Data Frame of ST2
    matches: List of matching Indeces (Tuples) --> matching_pulses()
    '''

    indeces_st1 = [] # store matching indeces seperatly for each ST
    indeces_st2 = []
    for i in range(len(matches)): 
        if type(matches[i][1]) == int: # store only indeces if there is an index entry for ST2
            indeces_st1.append(matches[i][0])
            indeces_st2.append(matches[i][1])

    print(f"Indeces of ST1: {indeces_st1}\nIndeces of ST2: {indeces_st2}")
    
    st1_sub = st1.iloc[indeces_st1].reset_index(drop=True)  # subset to only matching pulses
    st2_sub = st2.iloc[indeces_st2].reset_index(drop=True)

    # compare peak envelopes; only considering pulse matches with higher envelopes in ST1 than in ST2
    mask = (
        st1_sub["peak_env"].to_numpy()
        > st2_sub["peak_env"].to_numpy()
    )

    # subset again for this comparison
    st1_sub = st1_sub[mask]
    st2_sub = st2_sub[mask]

    return st1_sub, st2_sub

def matches_to_df(match_dict): 
    genotype = []
    trials = []
    conditions = []
    sample_type = []
    for i in range(len(match_dict)):
        if list(match_dict.keys())[i].__contains__("blank") or list(match_dict.keys())[i].__contains__("control"):
            genotype.append("no genotype")
            match_dict[list(match_dict.keys())[i]]["genotype"] = "no genotype"

            sample_type.append(re.split(r"(blank|control)",list(match_dict.keys())[i])[1])
            match_dict[list(match_dict.keys())[i]]["sample_type"] = re.split(r"(blank|control)",list(match_dict.keys())[i])[1]
        if not list(match_dict.keys())[i].__contains__("blank") and not list(match_dict.keys())[i].__contains__("control"):
            split_str = re.split(r"(_a|_b|_c)",list(match_dict.keys())[i])
            genotype.append(split_str[1][1])
            sample_type.append(split_str[0][4:])
            match_dict[list(match_dict.keys())[i]]["sample_type"] = split_str[0][4:]

            match_dict[list(match_dict.keys())[i]]["genotype"] = split_str[1][1]

        trial = list(match_dict.keys())[i].split(" ")[1]
        trials.append(trial[3:])
        match_dict[list(match_dict.keys())[i]]["trial"] = trial[3:]

        condition = list(match_dict.keys())[i].split("_")[-2]
        conditions.append(condition)

        match_dict[list(match_dict.keys())[i]]["condition"] = condition
    df_all_match = pd.concat(match_dict.values(), ignore_index=True)

    return df_all_match

def main():
    ###############################################
    # Command line arguments and Output directory #
    ###############################################
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type = str, required=True)
    args = parser.parse_args()

    #################
    # import config #
    #################
    with open(args.config, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    # output folder
    out = Path(config["output"]["outdir"])
    out.mkdir(parents = True, exist_ok = True)

    # input folder with detected pulses
    pulse_dir = Path(config["input"]["indir"])
    pulses = sorted(list(pulse_dir.rglob("st*.tsv")))

    # define unique keys to store all raw pulses in a dictionary
    key_list = []
    for i in range(len(pulses)):

        key_list.append(pulses[i].parts[-1] + " " + pulses[i].parts[-3])

    # build the dictionary of raw pulses for each data set
    pulse_dict = {}
    for i in range(len(pulses)):
        pulse_dict[key_list[i]] = pd.read_csv(pulses[i], sep = "\t")

    # split the keys for ST1 and ST2
    st1_keys = [key for key in pulse_dict if key.startswith("st1_")]
    st2_keys = [key for key in pulse_dict if key.startswith("st2_")]

    # split dictionaries based on split keys
    st1_dict = {key: pulse_dict[key] for key in st1_keys}
    st2_dict = {key: pulse_dict[key] for key in st2_keys}

    # matching of raw pulses
    matches_st1 = {}
    matches_st2 = {}

    for i in range(len(st1_keys)):
        current_df1 = st1_dict[st1_keys[i]]
        current_df2 = st2_dict[st2_keys[i]]
        st1 = current_df1["start_s"].to_numpy()
        st2 = current_df2["start_s"].to_numpy()

        print("\n" + " ".join(st1_keys[i].split("_")[1:]))

        index_pairs = matching_pulses(st1, st2, config["input"]["time"])
        count = 0
        for j in range(len(index_pairs)):
            if None not in index_pairs[j]:
                count = count +1
        print(f"Number of Pulses: {count}")
        
        current_match1, current_match2 = df_to_matches(current_df1, current_df2, index_pairs)
        matches_st1[st1_keys[i]] = current_match1
        matches_st2[st2_keys[i]] = current_match2

    df_all_st1 = matches_to_df(matches_st1)
    df_all_st2 = matches_to_df(matches_st2)

    df_all_st1.to_csv(out / "all_pulses_st1.tsv", sep = "\t", header = True, index = False)
    df_all_st2.to_csv(out / "all_pulses_st2.tsv", sep = "\t", header = True, index = False)

    


if __name__ == "__main__":
    main()