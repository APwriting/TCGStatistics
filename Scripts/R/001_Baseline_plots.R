#/usr/bin/r

#Loading Libraries

library(ggplot2);
library(cowplot);
theme_set(theme_cowplot());
library(ggpubr);

# Save current working directory
current_wd <- getwd()

tryCatch({
  # Own Libraries
  library(AnaMTG)
  
}, error = function(e) {
  
  message("Could not load AnaMTG package. Trying to load local source file...")
  
  script_wd <- dirname(rstudioapi::getSourceEditorContext()$path)
  setwd(script_wd)
  
  source_file <- "000_Functions_for_analysis_MTG_Commander.R"
  
  if (file.exists(source_file)) {
    source(source_file)
  } else {
    stop(paste(
      "Could not load AnaMTG or find the local source file:",
      source_file
    ))
  }
  
}, finally = {
  setwd(current_wd)
})
# Generating or loading plot data

data.df = data()

turn = c(0);
lands_played = c(0);
cards_drawn = c(7);

for (i in 1:20) {
  turn = c(turn, turn[i]+1);
  lands_played = c(lands_played, lands_played[i]+1);
  cards_drawn = c(cards_drawn, cards_drawn[i]+1);
}

data.df <- data.frame(
  turn = turn,
  lands_played = lands_played,
  Mana = lands_played,
  cards_drawn = cards_drawn
)
##life point plot
life.df = data()

turn = c(0);
life = c(40);


for (i in 1:20) {
  turn = c(turn, turn[i]+1);
  life = c( life, 40 );
}

life.df <- data.frame(
  turn = turn,
  life = life
)


#Creating Plots
Base_plot = ggplot(data.df, aes(x=turn, y=lands_played)) +
  geom_line(color = "darkgreen")+
  geom_point()+
  scale_x_continuous( name = "Turn in game")+
  scale_y_continuous(
    
    # Features of the first axis
    name = "Lands played",
    breaks = lands_played,
    
    # Add a second axis and specify its features
    sec.axis = sec_axis( trans=~.*1, breaks = lands_played, 
                         labels =cards_drawn, name="Cards drawn")
  )+
  background_grid();
Base_plot;


Life_plot = ggplot(life.df, aes(x=turn, y=life)) +
  geom_line(color = "darkgrey")+
  geom_point()+
  scale_x_continuous( name = "Turn in game")+
  scale_y_continuous(
    
    # Features of the first axis
    name = "Life points",
    breaks  = c(0,10,20,30,40,50),
    limits  = c(0,50),
    labels = c(0,10,20,30,40,50)
    );
Life_plot;


#Saving plots and/or data if necessary
plot_name = paste0("Chapter_4_1__Baseline_plot__", Sys.Date()  ,".png");
ggsave(plot_name, plot = Base_plot, 
       width = 6, height = 4, dpi = 300);

plot_name = paste0("Chapter_4_1__Lifeline_plot__", Sys.Date()  ,".png");
ggsave(plot_name, plot = Life_plot, 
       width = 6, height = 4, dpi = 300);








