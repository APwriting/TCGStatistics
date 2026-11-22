#/usr/bin/r

#Loading Libraries

library(ggplot2);
library(cowplot);
theme_set(theme_cowplot());
library(ggpubr);
library(geomtextpath);
library(reshape);

#Own Libraries
library(AnaMTG);

#Load local library
current_wd = getwd();
script_wd = dirname(rstudioapi::getSourceEditorContext()$path);
setwd( script_wd );
if(!exists("foo", mode="function")){
  
  source("000_Functions_for_analysis_MTG_Commander.R");
}else{
  stop("Please make sure that script 000_Functions_for_analysis_MTG_Commander.R is downloaded form the repository!");
}
setwd(current_wd);


#Generate the data

#Plot 1 Data 1
data.df = run_exact_land_base_test(exactX = 7, max_number_in_deck = 50, min_number_in_deck = 27,
                                    deck_size = 99, draws = 7);
data.df = data.df[ which(data.df$V>1  & data.df$N>=27  & data.df$N<=45), ];

#Plot 2 data 2
data.df = run_exact_land_base_test(exactX = 7, max_number_in_deck = 50, min_number_in_deck = 27,
                                   deck_size = 99, draws = 7);
Exact2_data.df = data.df[ which(data.df$V==2  & data.df$N>=20  & data.df$N<=49), ];
Exact3_data.df = data.df[ which(data.df$V==3  & data.df$N>=20  & data.df$N<=49), ];

Exact_2_3_combined_data.df = Exact3_data.df[,];
Exact_2_3_combined_data.df$V = c("2 and 3 combined");
Exact_2_3_combined_data.df$P = Exact2_data.df$P + Exact3_data.df$P;
df.list = list( Exact2_data.df, Exact3_data.df, Exact_2_3_combined_data.df );
Exact_2_3_combined_data.df <- merge_recurse(df.list);



#Plot
exact_ALL_land_base= ggplot(data.df, aes(x = N, y = P, group = V)) +
  geom_line(aes(color = V)) +
  geom_point(aes(color = V)) +
  theme_minimal()+
  scale_color_discrete(name = "Lands")+
  scale_y_continuous(
    name = "Probability exactly X land in starting hand",
  )+
  scale_x_continuous(breaks = c(27, 30, 32, 35, 37, 40, 42, 45),
    name = "Lands in deck (decksize = 99)",
  );
exact_ALL_land_base;

#Plot 2
Optimization_point = Exact_2_3_combined_data.df$N[which( Exact_2_3_combined_data.df$P == max(Exact_2_3_combined_data.df$P ))];
exact_2and3_land_base= ggplot(Exact_2_3_combined_data.df, aes(x = N, y = P, group = V)) +
  geom_line(aes(color = V)) +
  geom_point(aes(color = V)) +
  theme_minimal()+
  scale_color_discrete(name = "Lands")+
  scale_y_continuous(
    name = "Probability exactly X land in starting hand",
  )+
  scale_x_continuous(breaks = c(20, 22,25, 27, 30, 32, 35, 37, 40, 42, 45, 47, 50),
                     name = "Lands in deck (decksize = 99)",
  )+
  geom_vline( xintercept = Optimization_point)+
  geom_textvline(label = "Optimization point", xintercept = Optimization_point, vjust = -0.4, hjust = 0.8);
exact_2and3_land_base;


#Saving
plot_name = paste0("Chapter_4_4__exactALLland_plot__", Sys.Date()  ,".png")
ggsave(plot_name, plot = exact_ALL_land_base, 
       width = 6, height = 4, dpi = 300);
plot_name = paste0("Chapter_4_4__exactALLland_plot__", Sys.Date()  ,".png")
ggsave(plot_name, plot = exact_2and3_land_base, 
       width = 6, height = 4, dpi = 300);

