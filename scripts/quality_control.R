################################################################################
############################### Quality Control ################################
############################# Pulse Envelope Plots #############################
################################################################################

############################### Packages #######################################
library(ggplot2)
library(ggtext)
suppressPackageStartupMessages(library(tidyverse))
library(tidyverse)
library(patchwork)

############################ Read in Data ######################################
# all aligned pulses for ST1 and ST2
pulses1 <- read.table("../data/all_pulses_st1.tsv", 
                      sep = "\t", header = T)
pulses2 <- read.table("../data/all_pulses_st2.tsv", 
                      sep = "\t", header = T)

########################### Data preparation ###################################
message("Preparing the data...\n")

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

message("Creating Envelope Plots of Xenia Pulses...\n")
###### Peak Envelope Xenia during the Day (high variation in pulse rate) #######
pulses_merged_day <- pulses_merged[pulses_merged$condition == "light", ]
pulses_merged_xenia <- pulses_merged_day[pulses_merged_day$sample_type == "xenia", ]

p_xenia <- ggplot(pulses_merged_xenia, aes(fragmentID, peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F, na.rm = T) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ), na.rm = T)+
  scale_x_discrete(
    labels = c(
      "xenia a" =   "<i>X. umbellata</i> A",
      "xenia b" =   "<i>X. umbellata</i> B",
      "xenia c" =   "<i>X. umbellata</i> C")) +
  theme_classic() +
  theme(axis.text.x = ggtext::element_markdown(angle = 0,
                                               hjust = 0.5, 
                                               size = 12), 
        axis.text.y = element_text(size = 12), 
        axis.title.x = element_text(size = 12)) +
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

p_xenia_b <- ggplot(xenia_b, aes(as.factor(trial), peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F, na.rm = T) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ), na.rm = T)+
  theme_classic() +
  ylab("Peak Envelope [V]") +
  xlab("Trial") +
  labs(fill = "SoundTrap" ) +
  scale_y_continuous(limits = c(0.0005, 0.004),
                     breaks = seq(0.0005, 0.004, 0.0005)) +
  scale_fill_manual(values = c("1" = "#76B7B2", "2" = "#DCEFED")) +
  scale_color_manual(values = c("1" = "#76B7B2", "2" = "#DCEFED"), guide = "none") +
  theme(plot.title = ggtext::element_markdown(), 
        axis.text = element_text(size = 12), 
        #axis.text.y = element_text(size = 12),
        axis.title = element_text(size = 12))


p_combined <- p_xenia / (p_xenia_b + labs(title = "<i>X. umbellata</i> B")) + plot_layout(guides = "collect")


ggsave(
  filename = "../results/boxplot_xenia_quality.png",
  plot = p_combined,
  width = 18,
  height = 20,
  units = "cm",
  dpi = 300
)

##### Peak Envelope Dunca during the Night (high variation in pulse rate) ######
message("Creating Envelope Plots of Dunca Pulses...\n")
pulses_merged_night <- pulses_merged[pulses_merged$condition == "dark", ]
pulses_merged_dunca <- pulses_merged_night[pulses_merged_night$sample_type == "dunca", ]


p_dunca <- ggplot(pulses_merged_dunca, aes(fragmentID, peak_env, fill = as.factor(st))) + 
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
                                               size = 12), 
        axis.title.y = element_text(size = 12), 
        axis.text.y = element_text(size = 12)) +
  ylab("Peak Envelope [V]") +
  xlab("") +
  labs(fill = "SoundTrap" ) + 
  scale_fill_manual(values = c(
    "1" = "#F28E2B", 
    "2" = "#F9DDBD"
  )) +
  scale_y_continuous(limits = c(0.0005, 0.0506),
                     breaks = seq(0.0005, 0.0506, 0.005))

########### Peak Envelope of Dunca A during the Night of each Trial ############
dunca_a <- pulses_merged_dunca[pulses_merged_dunca$fragmentID == "dunca a", ]

p_dunca_a <- ggplot(dunca_a, aes(as.factor(trial), peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F, na.rm = T) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ), na.rm = T)+
  theme_classic() +
  ylab("Peak Envelope [V]") +
  xlab("Trial") +
  labs(fill = "SoundTrap" ) +
  scale_y_continuous(limits = c(0.0005, 0.0170),
                     breaks = seq(0.0005, 0.0170, 0.0015)) +
  scale_fill_manual(values = c("1" = "#F28E2B", "2" = "#F9DDBD")) +
  scale_color_manual(values = c("1" = "#F28E2B", "2" = "#F9DDBD"), guide = "none") +
  theme(plot.title = ggtext::element_markdown(), 
        axis.text.x = element_text(size = 12), 
        axis.text.y = element_text(size = 12),
        axis.title = element_text(size = 12))

p_combined <- p_dunca / (p_dunca_a + labs(title = "<i>D. axifuga</i> A")) + plot_layout(guides = "collect")

ggsave(
  filename = "../results/boxplot_dunca_quality.png",
  plot = p_combined,
  width = 18,
  height = 20,
  units = "cm",
  dpi = 300
)

########### Comparison with Blanks and Control for each Trial ##################
############### !!!envelope more random & lower level!!! #######################
message("Creating Envelope Plots of Blank and Dead Control Pulses...\n")
blank <- pulses_merged[pulses_merged$fragmentID == "blank", ]

p_blank <- ggplot(blank, aes(as.factor(trial), peak_env, fill = as.factor(st))) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F, na.rm = T) +
  geom_jitter(aes(fill = as.factor(st)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0.15,
                dodge.width = 0.75
              ), na.rm = T)+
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

p_control <- ggplot(control, aes(as.factor(trial), peak_env, fill = as.factor(st))) + 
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

p_combined <- p_blank / p_control

ggsave(
  filename = "../results/boxplot_controls_quality.png",
  plot = p_combined,
  width = 18,
  height = 20,
  units = "cm",
  dpi = 300
)

################################################################################
############################### Quality Control ################################
############################ Pearson Correlation ###############################
################################################################################

message("Calculating the Correlation of Pulse Rate and Peak Envelope...\n")

# pulse rates of each sample
pulse_counts <- read.table("../results/pulse_rate.tsv", 
                           sep = "\t", header = T)

# Correlation of pulse rate and mean peak envelope 
pulses_merged_corr <- pulses_merged[pulses_merged$st == 1, ]
pulses_merged_corr["frag_day"] <- paste(pulses_merged_corr$fragmentID, pulses_merged_corr$trial)
mean_env <- tapply(pulses_merged_corr$peak_env, pulses_merged_corr$frag_day, mean)
names(mean_env) <- str_replace_all(names(mean_env), " ", "_")
mean_env_df <- data.frame("frag_day" = names(mean_env), 
                          "mean_env" = unname(mean_env))

pulse_env_counts <- merge(pulse_counts, mean_env_df, by = "frag_day")
cor_test <- cor.test(pulse_env_counts$pulse_rate, pulse_env_counts$mean_env)

print(cor_test)
message("Wrote correlation test to ../results/correlation_test.txt\n")

capture.output(print(cor_test), file = "../results/correlation_test.txt")

message("Creating Correlation Plot...\n")
# correlation plot
p_corr <- ggplot(pulse_env_counts, aes(x = pulse_rate, y = mean_env)) +
  geom_point(na.rm = T) +
  geom_smooth(formula = y ~ x , method = "loess", na.rm = T) +
  theme_classic() +
  xlab("Pulse Rate [h⁻¹]") +
  ylab("Mean Peak Envelope [V]") + 
  scale_y_continuous(limits = c(0, 0.006),
                     breaks = seq(0, 0.006, 0.001)) +
  scale_x_continuous(limits = c(0, 15),
                     breaks = seq(0, 15, 1)) 


ggsave(
  filename = "../results/quality_correlation_plot.png",
  plot = p_corr,
  width = 18,
  height = 20,
  units = "cm",
  dpi = 300
)  

message("Finished!")
