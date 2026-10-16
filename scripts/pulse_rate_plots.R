################################################################################
########################### Pulse Rate Distribution ############################
################################################################################

############################### Packages #######################################
library(ggplot2)
library(ggtext)
library(patchwork)
suppressPackageStartupMessages(library(tidyverse))
library(tidyverse)

############################ Read in Data ######################################
message("Preparing the data...\n")

pulse_counts <- read.table("../results/pulse_rate.tsv", 
                           sep = "\t", header = T)

########### Pulse Rate of each Sample Type split for Day and Night #############
pulse_counts["conditions"] <- ifelse(pulse_counts$trial <= 7,"day", "night")
pulse_counts["cond_comb"] <- paste0(pulse_counts$sample_type, "_", pulse_counts$conditions)


message("Creating Pulse Rate Plots...\n")

# prepare cld 
cld_df <- read.table("~/Coral_Sound_Production/results/cld_table.tsv", 
                     sep = "\t", header = T)

label_df <- cld_df %>%
  mutate(.group = trimws(.group)) %>%
  left_join(
    pulse_counts %>%
      group_by(sample_type) %>%
      summarise(y_pos = 15),
    by = "sample_type")



# dark and light conditions merged
p_merged_cond <- ggplot(pulse_counts, aes(sample_type, pulse_rate, fill =cond_comb)) + 
  geom_boxplot(position = position_dodge(width = 0.75), outliers = F) +
  geom_jitter(aes(fill = as.factor(cond_comb)), color = "black", shape =21,
              position = position_jitterdodge(
                jitter.width = 0,
                dodge.width = 0.75
              )) +
  theme_classic() +
  theme(legend.position = "none", 
        axis.text.x = ggtext::element_markdown(
          angle = 0,
          hjust = 0.5, 
          size = 11), 
        axis.title.y = element_text(size = 11)) + 
  scale_fill_manual(values = c(
    "blank_day" = "#4E79A7", 
    "blank_night" = "#294E70",
    "control_day" = "#59A14F", 
    "control_night" = "#315F2F", 
    "dunca_day" = "#F28E2B", 
    "dunca_night" = "#965510", 
    "stylo_day" = "#B07AA1",
    "stylo_night" = "#634060", 
    "xenia_day" = "#76B7B2",
    "xenia_night" = "#326A67"))  +
  scale_x_discrete(
    labels = c(
      "blank" =   "Blank  ",
      "control" = "Dead   ",
      "dunca" = "<i>D. axifuga</i>",
      "stylo" = "<i>S. pistillata</i>",
      "xenia" = "<i>X. umbellata</i>")
  ) +
  scale_y_continuous(limits = c(0, 15),
                     breaks = seq(0, 15, 1)) +
  ylab("Pulse Rate [h⁻¹]") +
  xlab("") +
  geom_text(data = label_df,
            aes(x = sample_type, y = y_pos, label = .group),
            inherit.aes = FALSE, size = 5)


ggsave(
  filename = "../results/boxplot_merged_condition.png",
  plot = p_merged_cond,
  width = 18,
  height = 10,
  units = "cm",
  dpi = 300
)

################ Export pulse rates split for day and night ####################
pulse_rate_day <- pulse_counts[pulse_counts$conditions == "day", ]
pulse_rate_night <- pulse_counts[pulse_counts$conditions == "night", ]

#write.table(pulse_rate_day, "~/Dokumente/coral_sounds/leon_tables/pulse_rate_day.tsv", sep = "\t", row.names =F)
#write.table(pulse_rate_night, "~/Dokumente/coral_sounds/leon_tables/pulse_rate_night.tsv", sep = "\t", row.names =F)

######### Pulse Rate of each Sample X Colony split for Day and Night ###########

#' Create boxplots of pulse rates for each genotype
#' @param df pulse rate for a specific daytime condition
#' @return ggplot object 
plot_rate_cond <- function(df){
  p <- ggplot(df, aes(sample_type, pulse_rate, fill = fragmentID)) + 
    geom_boxplot(position = position_dodge(width = 0.75), outliers = F) + 
    geom_jitter(aes(fill = as.factor(fragmentID)), color = "black", shape =21,
                position = position_jitterdodge(
                  jitter.width = 0,
                  dodge.width = 0.75
                )) +
    theme_classic() +
    theme(legend.position = "none", 
          axis.text.x = element_markdown(angle = 0, 
                                         hjust = 0.5, 
                                         size = 12), 
          axis.title.x = element_text(size = 12), 
          axis.title.y = element_text(size = 12), 
          axis.text.y = element_text(size = 12)) + 
    scale_fill_manual(values = c(
      "blank" = "#4E79A7",
      "control" = "#59A14F",
      "dunca_a" = "#F28E2B", 
      "dunca_b" = "#F28E2B",
      "dunca_c" = "#F28E2B",
      "stylo_a" = "#B07AA1",
      "stylo_b" = "#B07AA1",
      "stylo_c" = "#B07AA1",
      "xenia_a" = "#76B7B2",
      "xenia_b" = "#76B7B2",
      "xenia_c" = "#76B7B2")) +
    scale_x_discrete(
      labels = c(
        "blank" =   "Blank  ",
        "control" = "Dead   ",
        "dunca" = "<i>D. axifuga</i>",
        "stylo" = "<i>S. pistillata</i>",
        "xenia" = "<i>X. umbellata</i>")
    ) + 
    ylab("Pulse Rate [h⁻¹]") +
    xlab("") 
  
  return(p)
}

# day
p_rate_day <- plot_rate_cond(pulse_rate_day) +
  scale_y_continuous(limits = c(0, 15),
                     breaks = seq(0, 15, 1))

# night
p_rate_night <- plot_rate_cond(pulse_rate_night) +
  scale_y_continuous(limits = c(0, 9),
                     breaks = seq(0, 9, 1))

p_combined <- 
  (p_rate_day + labs(title = "Day")) /
  (p_rate_night + labs(title = "Night"))

ggsave(
  filename = "../results/boxplot_each_cond.png",
  plot = p_combined,
  width = 18,
  height = 20,
  units = "cm",
  dpi = 300
)


################################## Anova #######################################

message("Calculation of the ANOVA for the colonies of each coral...\n")

coral_aov <- function(df, coral){
  result_list <- list()
  coral_df <- df[df$sample_type == coral, ]
  
  coral_anova <- aov(data = coral_df, 
                     formula = pulse_rate ~ genotype)
  
  summary_aov <- summary(coral_anova)
  
  if(summary_aov[[1]]$`Pr(>F)`[1] < 0.05){
    coral_tukey <- TukeyHSD(coral_anova)
    result_list[1] <- summary_aov
    result_list[2] <- coral_tukey
    
    return(result_list)
  } else {
    return(summary_aov)
  }
}

for(i in c("dunca", "stylo", "xenia")){
  message(paste0(i, "\n"))
  result <- coral_aov(pulse_counts, i)
  print(result[[1]])
  message(paste0("Wrote ANOVA to ",  "../results/", i, "_anova.txt"))
  capture.output(print(result[[1]]), 
                 file = paste0("../results/", i, "_anova.txt"))
  
  if(length(result) == 2){
    print(result[[2]])
    message(paste0("Wrote ANOVA to ",  "../results/", i, "_tukey.txt"))
    capture.output(print(result[[2]]), 
                   file = paste0("../results/", i, "_tukey.txt"))
  }
}

print(cor_test)
message("Wrote correlation test to ../results/correlation_test.txt\n")

capture.output(print(cor_test), file = "../results/correlation_test.txt")


message("Finished!")


################### new plot for raw pulse counts not pulse rate ###############

# raw_counts <- read.table("~/Coral_Sound_Production/results/raw_pulse_counts.tsv", sep = "\t", header = T)
# raw_counts["fragmentID"] <- paste0(raw_counts$sample_type,"_",raw_counts$genotype)
# raw_counts["fragmentID"] <- replace(raw_counts$fragmentID, raw_counts$fragmentID == "blank_no genotype", "blank")
# raw_counts["fragmentID"] <- replace(raw_counts$fragmentID, raw_counts$fragmentID == "control_no genotype", "control")
# 
# raw_counts_st1 <- raw_counts[raw_counts$st == 1, ]
# raw_counts_st2 <- raw_counts[raw_counts$st == 2, ]
# 
# p_raw_st1 <- ggplot(raw_counts_st1, aes(sample_type, Count, fill = fragmentID)) + 
#    geom_boxplot(position = position_dodge(width = 0.75), outliers = F) + 
#    theme_classic() +
#   theme(legend.position = "none",
#         axis.text.x = element_markdown(angle = 0,
#                                        hjust = 0.5,
#                                        size = 12),
#         axis.title.x = element_text(size = 12),
#         axis.title.y = element_text(size = 12), 
#         axis.text.y = element_text(size = 12)) +
#   scale_fill_manual(values = c(
#     "blank" = "#4E79A7",
#     "control" = "#59A14F",
#     "dunca_a" = "#F28E2B",
#     "dunca_b" = "#F28E2B",
#     "dunca_c" = "#F28E2B",
#     "stylo_a" = "#B07AA1",
#     "stylo_b" = "#B07AA1",
#     "stylo_c" = "#B07AA1",
#     "xenia_a" = "#76B7B2",
#     "xenia_b" = "#76B7B2",
#     "xenia_c" = "#76B7B2")) +
#   scale_x_discrete(
#     labels = c(
#       "blank" =   "Blank  ",
#       "control" = "Dead   ",
#       "dunca" = "<i>D. axifuga<i/>",
#       "stylo" = "<i>S. pistillata</i>",
#       "xenia" = "<i>X. umbellata</i>")
#   ) +
#   scale_y_continuous(
#     breaks = seq(0, 650, by = 50)
#   )+
#   ylab("Pulse Counts") +
#   xlab("")
# 
# p_raw_st2 <- ggplot(raw_counts_st2, aes(sample_type, Count, fill = fragmentID)) + 
#   geom_boxplot(position = position_dodge(width = 0.75), outliers = F) + 
#   theme_classic() +
#   theme(legend.position = "none",
#         axis.text.x = element_markdown(angle = 0,
#                                        hjust = 0.5,
#                                        size = 12),
#         axis.title.x = element_text(size = 12),
#         axis.title.y = element_text(size = 12), 
#         axis.text.y = element_text(size = 12)) +
#   scale_fill_manual(values = c(
#     "blank" = "#4E79A7",
#     "control" = "#59A14F",
#     "dunca_a" = "#F28E2B",
#     "dunca_b" = "#F28E2B",
#     "dunca_c" = "#F28E2B",
#     "stylo_a" = "#B07AA1",
#     "stylo_b" = "#B07AA1",
#     "stylo_c" = "#B07AA1",
#     "xenia_a" = "#76B7B2",
#     "xenia_b" = "#76B7B2",
#     "xenia_c" = "#76B7B2")) +
#   scale_x_discrete(
#     labels = c(
#       "blank" =   "Blank  ",
#       "control" = "Dead   ",
#       "dunca" = "<i>D. axifuga<i/>",
#       "stylo" = "<i>S. pistillata</i>",
#       "xenia" = "<i>X. umbellata</i>")
#   ) +
#   scale_y_continuous(
#     breaks = seq(0, 130, by = 10)
#   )+
#   ylab("Pulse Counts") +
#   xlab("")
# 
# 
# 
# p_combined <- 
#   (p_raw_st1 + labs(title = "SoundTrap 1")) /
#   (p_raw_st2 + labs(title = "SoundTrap 2"))
# p_combined
# 
# sum(raw_counts$Count)
# 
# sum(raw_counts_st1$Count)
# 
# sum(raw_counts_st2$Count)
