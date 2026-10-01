################################################################################
############################### Quality Control ################################
############################# Pulse Envelope Plots #############################
################################################################################

############################### Packages #######################################
library(ggplot2)
library(ggtext)
library(tidyverse)

############################ Read in Data ######################################
# all aligned pulses for ST1 and ST2
pulses1 <- read.table("~/Coral_Sound_Production/data/all_pulses_st1.tsv", 
                      sep = "\t", header = T)
pulses2 <- read.table("~/Coral_Sound_Production/data/all_pulses_st2.tsv", 
                      sep = "\t", header = T)

########################### Data preparation ###################################
# subset to necessary metadata
pulses1 <- pulses1[, c("peak_env", "duration_s", "sample_type", "genotype", "trial", "condition")]
pulses2 <- pulses2[, c("peak_env", "duration_s", "sample_type", "genotype", "trial", "condition")]

# add col for ST to distinguish between pulse entries
pulses1$st <- 1
pulses2$st <- 2

# merge ST1 and ST2
pulses_merged <- rbind(pulses1, pulses2)

# add fragmentID
pulses_merged$fragmentID <- paste(pulses_merged$sample_type, pulses_merged$genotype)
pulses_merged$fragmentID <- replace(pulses_merged$fragmentID, 
                                     pulses_merged$fragmentID == "blank no genotype", "blank")
pulses_merged$fragmentID <- replace(pulses_merged$fragmentID, 
                                     pulses_merged$fragmentID == "control no genotype", "control")

###### Peak Envelope Xenia during the Day (high variation in pulse rate) #######
pulses_merged_day <- pulses_merged[pulses_merged$condition == "light", ]
pulses_merged_xenia <- pulses_merged_day[pulses_merged_day$sample_type == "xenia", ]

ggplot(pulses_merged_xenia, aes(fragmentID, peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ))+
  scale_x_discrete(
    labels = c(
      "xenia a" =   "<i>X. umbellata</i> A",
      "xenia b" =   "<i>X. umbellata</i> B",
      "xenia c" =   "<i>X. umbellata</i> C")) +
  theme_classic() +
  theme(axis.text.x = ggtext::element_markdown(angle = 0,
                                               hjust = 0.5, 
                                               size = 11),
        legend.title = element_text("SoundTrap")) +
  ylab("Peak Envelope [V]") +
  xlab("") +
  labs(fill = "SoundTrap" ) + 
  scale_fill_manual(values = c(
    "1" = "#76B7B2", 
    "2" = "#DCEFED"
  )) +
  scale_y_continuous(limits = c(0.0005, 0.004),
                     breaks = seq(0.0005, 0.004, 0.0005))

############# Peak Envelope of Xenia B during the Day of each Trial ############

xenia_b <- pulses_merged_xenia[pulses_merged_xenia$fragmentID == "xenia b", ]

ggplot(xenia_b, aes(as.factor(trial), peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ))+
  theme_classic() +
  ylab("Peak Envelope [V]") +
  xlab("Trial") +
  labs(fill = "SoundTrap" ) +
  scale_y_continuous(limits = c(0.0005, 0.004),
                     breaks = seq(0.0005, 0.004, 0.0005)) +
  scale_fill_manual(values = c("1" = "#76B7B2", "2" = "#DCEFED")) +
  scale_color_manual(values = c("1" = "#76B7B2", "2" = "#DCEFED"), guide = "none")

##### Peak Envelope Dunca during the Night (high variation in pulse rate) ######
pulses_merged_night <- pulses_merged[pulses_merged$condition == "dark", ]
pulses_merged_dunca <- pulses_merged_night[pulses_merged_night$sample_type == "dunca", ]


ggplot(pulses_merged_dunca, aes(fragmentID, peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ))+
  scale_x_discrete(
    labels = c(
      "dunca a" =   "<i>D. axifuga</i> A",
      "dunca b" =   "<i>D. axifuga</i> B",
      "dunca c" =   "<i>D. axifuga</i> C")) +
  theme_classic() +
  theme(axis.text.x = ggtext::element_markdown(angle = 0,
                                               hjust = 0.5, 
                                               size = 11),
        legend.title = element_text("SoundTrap")) +
  ylab("Peak Envelope [V]") +
  xlab("") +
  labs(fill = "SoundTrap" ) + 
  scale_fill_manual(values = c(
    "1" = "#F28E2B", 
    "2" = "#F9DDBD"
  )) +
  scale_y_continuous(limits = c(0.0005, 0.05),
                     breaks = seq(0.0005, 0.05, 0.0015))

########### Peak Envelope of Dunca A during the Night of each Trial ############
dunca_a <- pulses_merged_dunca[pulses_merged_dunca$fragmentID == "dunca a", ]

ggplot(dunca_a, aes(as.factor(trial), peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ))+
  theme_classic() +
  ylab("Peak Envelope [V]") +
  xlab("Trial") +
  labs(fill = "SoundTrap" ) +
  scale_y_continuous(limits = c(0.0005, 0.0170),
                     breaks = seq(0.0005, 0.0170, 0.0015)) +
  scale_fill_manual(values = c("1" = "#F28E2B", "2" = "#F9DDBD")) +
  scale_color_manual(values = c("1" = "#F28E2B", "2" = "#F9DDBD"), guide = "none")

########### Comparison with Blanks and Control for each Trial ##################
############### !!!envelope more random & lower level!!! #######################
blank <- pulses_merged[pulses_merged$fragmentID == "blank", ]

ggplot(blank, aes(as.factor(trial), peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ))+
  theme_classic() +
  ylab("Peak Envelope [V]") +
  xlab("Trial") +
  labs(fill = "SoundTrap" ) +
  scale_y_continuous(limits = c(0.0005, 0.003),
                     breaks = seq(0.0005, 0.003, 0.0005)) +
  scale_fill_manual(values = c("1" = "#4E79A7", "2" = "#B8C9DB")) +
  scale_color_manual(values = c("1" = "#4E79A7", "2" = "#B8C9DB"), guide = "none")

# now the same for dead control
control <- pulses_merged[pulses_merged$fragmentID == "control", ]

ggplot(control, aes(as.factor(trial), peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ))+
  theme_classic() +
  ylab("Peak Envelope [V]") +
  xlab("Trial") +
  labs(fill = "SoundTrap" ) +
  scale_y_continuous(limits = c(0.0005, 0.003),
                      breaks = seq(0.0005, 0.003, 0.0005)) +
  scale_fill_manual(values = c("1" = "#59A14F", "2" = "#A8D5A0")) +
  scale_color_manual(values = c("1" = "#59A14F", "2" = "#A8D5A0"), guide = "none")

################################################################################
############################### Quality Control ################################
############################ Pearson Correlation ###############################
################################################################################

# pulse rates of each sample
pulse_counts <- read.table("~/Dokumente/coral_sounds/leon_tables/pulse_rate.tsv", 
                           sep = "\t", header = T)

# Correlation of pulse rate and mean peak envelope 
pulses_merged_corr <- pulses_merged[pulses_merged$st == 1, ]
pulses_merged_corr["frag_day"] <- paste(pulses_merged_corr$fragmentID, pulses_merged_corr$trial)
mean_env <- tapply(pulses_merged_corr$peak_env, pulses_merged_corr$frag_day, mean)
names(mean_env) <- str_replace_all(names(mean_env), " ", "_")
mean_env_df <- data.frame("frag_day" = names(mean_env), 
                          "mean_env" = unname(mean_env))

pulse_env_counts <- merge(pulse_counts, mean_env_df, by = "frag_day")
cor(pulse_env_counts$pulse_rate, pulse_env_counts$mean_env,method = "pearson")
cor.test(pulse_env_counts$pulse_rate, pulse_env_counts$mean_env)

# correlation plot
ggplot(pulse_env_counts, aes(x = pulse_rate, y = mean_env)) +
  geom_point() +
  geom_smooth() +
  theme_classic() +
  xlab("Pulse Rate [h⁻¹]") +
  ylab("Mean Peak Envelope [V]") + 
  scale_y_continuous(limits = c(0, 0.006),
                     breaks = seq(0, 0.006, 0.001)) +
  scale_x_continuous(limits = c(0, 15),
                     breaks = seq(0, 15, 1)) 
  
