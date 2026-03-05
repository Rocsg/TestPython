# Load necessary libraries
# We use base R for data and dplyr/ggplot2 for plotting
# If not installed, you might need: install.packages(c("ggplot2", "dplyr", "tidyr"))

library(ggplot2)
library(dplyr)
library(tidyr)

# -----------------------------
# Data Entry
# -----------------------------
# Helper wrapper not strictly needed in R, we just build the dataframe directly.
# Structure: Treatment, Light, Trait, Mean, Std

data_list <- list(
  # East
  list(Treatment="East", Light="FS",  Trait="Yield",  Mean=12, Std=2),
  list(Treatment="East", Light="FS",  Trait="Height", Mean=20, Std=3),
  list(Treatment="East", Light="FS",  Trait="Width",  Mean=-4, Std=1),
  list(Treatment="East", Light="FS",  Trait="Money",  Mean=1,  Std=3),
  
  list(Treatment="East", Light="NFS", Trait="Yield",  Mean=4,  Std=1),
  list(Treatment="East", Light="NFS", Trait="Height", Mean=8,  Std=2),
  list(Treatment="East", Light="NFS", Trait="Width",  Mean=-2, Std=3),
  list(Treatment="East", Light="NFS", Trait="Money",  Mean=-6, Std=4),

  # West
  list(Treatment="West", Light="FS",  Trait="Yield",  Mean=-8, Std=1),
  list(Treatment="West", Light="FS",  Trait="Height", Mean=-2, Std=1),
  list(Treatment="West", Light="FS",  Trait="Width",  Mean=23, Std=4),
  list(Treatment="West", Light="FS",  Trait="Money",  Mean=13, Std=1),

  list(Treatment="West", Light="NFS", Trait="Yield",  Mean=7,  Std=2),
  list(Treatment="West", Light="NFS", Trait="Height", Mean=6,  Std=2),
  list(Treatment="West", Light="NFS", Trait="Width",  Mean=7,  Std=6),
  list(Treatment="West", Light="NFS", Trait="Money",  Mean=3,  Std=5),

  # Central
  list(Treatment="Central", Light="FS",  Trait="Yield",  Mean=0,  Std=7),
  list(Treatment="Central", Light="FS",  Trait="Height", Mean=5,  Std=1),
  list(Treatment="Central", Light="FS",  Trait="Width",  Mean=21, Std=4),
  list(Treatment="Central", Light="FS",  Trait="Money",  Mean=1,  Std=3),

  list(Treatment="Central", Light="NFS", Trait="Yield",  Mean=23, Std=4),
  list(Treatment="Central", Light="NFS", Trait="Height", Mean=18, Std=0),
  list(Treatment="Central", Light="NFS", Trait="Width",  Mean=6,  Std=2),
  list(Treatment="Central", Light="NFS", Trait="Money",  Mean=-1, Std=3)
)

df <- bind_rows(data_list)

# -----------------------------
# Ordering logic
# -----------------------------
# "La plus grande différence FS/NFS doit être en haut, la plus petite doit etre en bas."

# Compute abs difference per trait (averaged across treatments, like the Python script)
trait_order <- df %>%
  group_by(Trait) %>%
  summarise(
    Avg_FS = mean(Mean[Light == "FS"], na.rm=TRUE),
    Avg_NFS = mean(Mean[Light == "NFS"], na.rm=TRUE),
    Diff = abs(Avg_FS - Avg_NFS)
  ) %>%
  arrange(Diff) %>% # Smallest to Largest
  pull(Trait)

# Print differences for verification
print("Computed differences (|Avg FS - Avg NFS|):")
df %>%
  group_by(Trait) %>%
  summarise(
    Avg_FS = mean(Mean[Light == "FS"], na.rm=TRUE),
    Avg_NFS = mean(Mean[Light == "NFS"], na.rm=TRUE),
    Diff = abs(Avg_FS - Avg_NFS)
  ) %>%
  arrange(Diff) %>%
  print()

# Set factor levels. 
# In ggplot Y axis, let's put Smallest at Bottom -> Largest at Top.
# So levels should be Ascending Diff.
df$Trait <- factor(df$Trait, levels = trait_order)

# Order Treatments: East, West, Central (as in Python script list order)
# Python script order: data = {East, West, Central}
# To make them appear top-to-bottom within the facet or Y-axis, we need to consider how ggplot plots.
# If Y is continuous/factor, default is bottom-up.
# We want "East (top), West, Central (bottom)" usually for reading?
# The Python script layout loops East, West, Central and adds `row_gap`.
# So East is at Y=0, West Y=1, Central Y=2.
# Then `invert_yaxis()` flips it. So East is Top (Y=0 -> Top).
# To replicate "East Top, Central Bottom" in ggplot y-axis, we need levels = c("Central", "West", "East").
df$Treatment <- factor(df$Treatment, levels = c("Central", "West", "East"))

# -----------------------------
# Reshape for Dumbbell Plotting
# -----------------------------
# We need FS and NFS in same row to draw segments
df_wide <- df %>%
  pivot_wider(
    names_from = Light,
    values_from = c(Mean, Std)
  )

# Colors
c_fs  <- "#0B3D91"
c_nfs <- "#8B1E1E"

# -----------------------------
# Plot
# -----------------------------
# Capsule error bars need to be simulated with geom_segment and big size + rounded ends

p <- ggplot(df_wide, aes(y = Treatment)) +
  
  # 1. Connecting line (black)
  geom_segment(
    aes(x = Mean_FS, xend = Mean_NFS, y = Treatment, yend = Treatment),
    color = "black", linewidth = 0.8
  ) +
  
  # 2. Error Capsules (Transparent, Thick, Rounded)
  # FS
  geom_segment(
    aes(x = Mean_FS - Std_FS, xend = Mean_FS + Std_FS, y = Treatment, yend = Treatment),
    color = c_fs, alpha = 0.12, linewidth = 5, lineend = "round"
  ) +
  # NFS
  geom_segment(
    aes(x = Mean_NFS - Std_NFS, xend = Mean_NFS + Std_NFS, y = Treatment, yend = Treatment),
    color = c_nfs, alpha = 0.12, linewidth = 5, lineend = "round"
  ) +
  
  # 3. Markers
  geom_point(aes(x = Mean_FS), fill = c_fs, shape = 21, size = 5, color = "black") +
  geom_point(aes(x = Mean_NFS), fill = c_nfs, shape = 21, size = 5, color = "black") +
  
  # Layout
  facet_grid(Trait ~ ., switch = "y") + # Blocks vertically
  theme_minimal() +
  labs(x = "Value", y = NULL) +
  
  # Custom Theme to match styles
  theme(
    strip.text.y.left = element_text(angle = 0, size = 12, face = "bold", hjust = 1),
    strip.placement = "outside",
    panel.grid.major.y = element_blank(), # Remove Y grid for cleaner look
    panel.grid.minor = element_blank(),
    panel.grid.major.x = element_line(color = "grey90"),
    axis.text.y = element_text(size = 9, color = "grey30"),
    # Add separating lines between facets if possible, or rely on strip background
    panel.border = element_rect(color = NA, fill = NA),
    strip.background = element_blank()
  ) +
  
  # Add vertical line at 0
  geom_vline(xintercept = 0, linetype = "solid", color = "black", alpha = 0.2, linewidth = 0.5)

# Save or Display
# ggsave("plot_dumbbell_r.png", p, width = 10, height = 8, dpi = 130)
print(p)
