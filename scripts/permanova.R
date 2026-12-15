library(vegan)

input_day <- read.table("~/Downloads/input_pca_day_coral_sounds.tsv", sep = "\t", header = T)
input_night <- read.table("~/Downloads/input_pca_night_coral_sounds.tsv", sep = "\t", header = T)

meta_day <- read.table("~/Downloads/input_pca_day_metadata_coral_sounds.tsv", sep = "\t", header = T)
meta_night <- read.table("~/Downloads/input_pca_night_metadata_coral_sounds.tsv", sep = "\t", header = T)

input_day$cluster <- NULL
input_night$cluster <- NULL

meta_day$trial <- as.factor(meta_day$trial)
meta_day$sample_type <- as.factor(meta_day$sample_type)

meta_night$trial <- as.factor(meta_night$trial)
meta_night$sample_type <- as.factor(meta_night$sample_type)

spectral_permutation <- function(meta_cond, input_cond){
  print(paste("Analysis of", deparse(substitute(input_cond))))
  how_cond <- how(within = Within(meta_cond$trial, type = "free"),
                 plots = Plots(type = "none"), nperm = 9999)
  
  D_full <- vegdist(input_cond, method = "euclidean")
  
  perm <- adonis2(D_full ~ trial + sample_type, 
          data = meta_cond, 
          permutations = how_cond, 
          by = "margin")
  
  beta <- permutest(betadisper(D_full, 
                       group = meta_cond$sample_type), 
            permutations = how_cond)
  
  print(perm)
  print(beta)
}

spectral_permutation(meta_day, input_day)
spectral_permutation(meta_night, input_night)

spectral_permutation_pairwise <- function(meta_cond, input_cond){
  how_cond <- how(within = Within(meta_cond$trial, type = "free"),
                 plots = Plots(type = "none"), nperm = 9999)
  combinations <- combn(unique(meta_cond$sample_type), 2)
  df <- data.frame()
  
  for(i in 1:ncol(combinations)){
    sub_meta <- meta_cond[meta_cond$sample_type %in% combinations[,i],]
    sub_input <- input_cond[which(meta_cond$sample_type %in% combinations[,i]),]
    
    text <- paste("Current Comparison:",combinations[,i][1], "vs.", combinations[,i][2])
    print(text)
    
    D_sub <- vegdist(sub_input, method = "euclidean")
    
    perm <- adonis2(D_sub ~ trial + sample_type, 
                    data = sub_meta, 
                    permutations = how_cond, 
                    by = "margin")
    
    beta <- permutest(betadisper(D_sub, 
                                 group = sub_meta$sample_type), 
                      permutations = how_cond)
    
    df <- rbind(df, 
                data.frame(
                  "Comparison" = paste(combinations[,i][1], "vs.", combinations[,i][2]), 
                  "F Beta Dispersion" = beta$tab$F[1], 
                  "adj. P Beta Dispersion" = beta$tab$`Pr(>F)`[1], 
                  "pseudo-F PERMANOVA" = perm$F[2], 
                  "adj. P PERMANOVA" = perm$`Pr(>F)`[2], 
                  "Df" = 1, 
                  "R2" = perm$R2[2]
                ))
  }
  
  df$adj..P.Beta.Dispersion <- p.adjust(df$adj..P.Beta.Dispersion, method = "holm")
  df$adj..P.PERMANOVA <- p.adjust(df$adj..P.PERMANOVA, method = "holm")
  
  return(df)
}

df_day <- spectral_permutation_pairwise(meta_day, input_day)
df_night <- spectral_permutation_pairwise(meta_night, input_night)

df_day["condition"] <- "Day"
df_night["condition"] <- "Night"
df_night
df_all <- rbind(df_day, df_night)

df_all[order(df_all$Comparison, decreasing = F), ]
