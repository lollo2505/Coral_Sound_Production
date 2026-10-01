################################################################################
########################### Pulse Rate Distribution ############################
################################################################################

############################### Packages #######################################
library(ggplot2)
library(ggtext)
library(patchwork)

############################ Read in Data ######################################
pulse_counts <- read.table("~/Dokumente/coral_sounds/leon_tables/pulse_rate.tsv", 
                           sep = "\t", header = T)

########### Pulse Rate of each Sample Type split for Day and Night #############
pulse_counts["conditions"] <- ifelse(pulse_counts$trial <= 7,"day", "night")
pulse_counts["cond_comb"] <- paste0(pulse_counts$sample_type, "_", pulse_counts$conditions)

# dark and light conditions merged
p_merged_cond <- ggplot(pulse_counts, 
                        aes(sample_type, pulse_rate, fill = cond_comb)) + 
  geom_boxplot(position = position_dodge(width = 0.75), 
               outliers = F) +
  geom_jitter(aes(fill = as.factor(cond_comb)), 
              color = "black", 
              shape =21,
              position = position_jitterdodge(jitter.width = 0, 
                                              dodge.width = 0.75)) +
  theme_classic() +
  theme(legend.position = "none", 
        axis.text.x = element_markdown(angle = 0, hjust = 0.5, size = 11), 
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
      "dunca" = "<i>D. axifuga<i/>",
      "stylo" = "<i>S. pistillata</i>",
      "xenia" = "<i>X. umbellata</i>")
  ) +
  scale_y_continuous(limits = c(0, 15),
                     breaks = seq(0, 15, 1)) +
  ylab("Pulse Rate [h⁻¹]") +
  xlab("")

p_merged_cond

ggsave(
  filename = "~/Dokumente/coral_sounds/leon_plots/pulse_rate/boxplot_merged_condition.png",
  plot = p_merged_cond,
  width = 18,
  height = 10,
  units = "cm",
  dpi = 300
)

################ Export pulse rates split for day and night ####################
pulse_rate_day <- pulse_counts[pulse_counts$conditions == "day", ]
pulse_rate_night <- pulse_counts[pulse_counts$conditions == "night", ]

write.table(pulse_rate_day, "~/Dokumente/coral_sounds/leon_tables/pulse_rate_day.tsv", sep = "\t", row.names =F)
write.table(pulse_rate_night, "~/Dokumente/coral_sounds/leon_tables/pulse_rate_night.tsv", sep = "\t", row.names =F)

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
                                         size = 11), 
          axis.title.y = element_text(size = 11)) + 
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
        "dunca" = "<i>D. axifuga<i/>",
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

p_combined <- p_rate_day / p_rate_night

ggsave(
  filename = "~/Dokumente/coral_sounds/leon_plots/pulse_rate/boxplot_condition_each.png",
  plot = p_combined,
  width = 18,
  height = 20,
  units = "cm",
  dpi = 300
)