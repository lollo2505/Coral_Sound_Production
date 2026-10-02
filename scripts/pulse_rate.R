################################################################################
########################### Pulse Rate Calculation #############################
################################################################################

############################ Read in Data ######################################
message("Preparing the data...\n")


# Aligned Audio Pulses in ST1 of each sample
pulses <- read.table("../data/all_pulses_st1.tsv", 
                     sep = "\t", header = T)

# Audio Recording Length of ST1 
durations <- read.table("../data/durations_raw_st1.tsv", 
                        sep = "\t", header = T)

# Cut-off length for each recording 
readins <- read.table("../data/metadata/sample_read_time.csv", 
                      sep = ",", header = T)

########################### Data preparation ###################################
#' Define an ID for each sample type & genotype combination & day of recording
#' @param df either pulses data frame or duration data frame
#' @return df with "fragmentID" column = sample type X genotype or colony 
#'                 "frag_day"   column = sample type X genotype X trial 
set_unique_id <- function(df){
  
  df$fragmentID <- paste0(df$sample_type, "_", df$genotype)
  df$fragmentID <- replace(df$fragmentID, 
                           df$fragmentID == "blank_no genotype", "blank")
  df$fragmentID <- replace(df$fragmentID, 
                           df$fragmentID == "control_no genotype", "control")
  
  df$frag_day <- paste0(df$fragmentID, "_", df$trial)
  
  return(df)
}

pulses <- set_unique_id(pulses)
durations <- set_unique_id(durations)

# subset readins to only ST1 
readins <- readins[readins$st == 1, ]

# add sum col of the time cut-off from raw duration
readins["sum"] <- readins$Start_left + readins$Stop_right

# add frag_day columns identical to pulses & durations
readins["frag_day"] <- paste0(readins$sample, "_", readins$Trial)

########################### Pulse Rate Calculation #############################
message("Pulse Rate Calculation...\n")

# samples were no aligned pulses were detected
missing_pulses <- setdiff(unique(readins$frag_day), unique(pulses$frag_day))

# amount of pulses detected in each sample
pulse_counts <- as.data.frame(table(pulses$frag_day))
colnames(pulse_counts) <- c("frag_day", "count")

# sort durations & readins by frag_day col to get same samples in each row
durations <- durations[order(durations$frag_day),]
readins <- readins[order(readins$frag_day), ]

# diff col stores the actual considered duration
durations["diff"] <- durations$duration - readins$sum

# calculate pulse rate per hour 
pulse_counts["diff"] <- durations[match(pulse_counts$frag_day, durations$frag_day), "diff"]
pulse_counts["pulse_rate"] <- (pulse_counts$count / pulse_counts$diff) * 360
pulse_counts$frag_day <- as.character(pulse_counts$frag_day)

############################ Pulse Rate Export #################################
#' Adding metadata to pulse rates
#' @param df pulse count table
#' @param col metadata column to add to pulse rates
#' @return pulse rate with metadata 
add_meta_to_rate <- function(df, col){
  df[col] <- durations[match(df$frag_day, durations$frag_day), col]
  
  return(df)
}

# add sample type genotype & trial to pulse rates 
for(i in c("sample_type", "genotype", "trial")){
  pulse_counts <- add_meta_to_rate(pulse_counts, i)
}

# add fragment ID to pulse rates
pulse_counts <- set_unique_id(pulse_counts)

# add missing samples with 0 counts to pulse_counts
missing_df <- data.frame("frag_day" = missing_pulses, 
                         "count" = 0)

missing_df$diff <- durations[match(missing_df$frag_day, durations$frag_day), "diff"]
missing_df$pulse_rate <- 0
missing_df$sample_type <- durations[match(missing_df$frag_day, durations$frag_day), "sample_type"]
missing_df$genotype <- durations[match(missing_df$frag_day, durations$frag_day), "genotype"]
missing_df$trial <- durations[match(missing_df$frag_day, durations$frag_day), "trial"]
missing_df$fragmentID <- durations[match(missing_df$frag_day, durations$frag_day), "fragmentID"]

pulse_counts <- rbind(pulse_counts, missing_df)
pulse_counts <- pulse_counts[order(pulse_counts$frag_day), ]

message("Writing Pulse Rates to ../results/pulse_rate.tsv\n")

write.table(pulse_counts, "../results/pulse_rate.tsv", 
            sep = "\t", row.names = F)

message("Finished!")
