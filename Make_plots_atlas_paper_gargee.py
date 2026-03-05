import csv
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict

# Configuration
CSV_PATH = "/home/rfernandez/Bureau/A_Test/Gargee/plots_paper_atlas/Ellipsoid_bounding_box_2.csv"

# Filter control: Set to True to exclude specimens marked as "No", False to include all
EXCLUDE_NO_SPECIMENS = True

# Unit conversion: resolution is 35 µm per pixel
PIXEL_SIZE_UM = 35  # µm per pixel
PIXEL_SIZE_MM = PIXEL_SIZE_UM / 1000  # mm per pixel (0.035 mm)
VOLUME_CONVERSION = PIXEL_SIZE_MM ** 3  # px³ to mm³
AREA_CONVERSION = PIXEL_SIZE_MM ** 2  # px² to mm²

# Time points with days
TIME_LABELS = {
    't1': 't1 (day 1)',
    't2': 't2 (day 29)',
    't3': 't3 (day 77)',
    't4': 't4 (day 141)'
}
TIME_DAYS = {'t1': 1, 't2': 29, 't3': 77, 't4': 141}


def generate_colormaps():
    """
    Generate colormaps for PCH vs CT and for the four grape varieties.
    Returns dictionaries with color progressions for each category.
    """
    # PCH (bad guy) - Red tones with 4 shades (lightest to darkest for T1->T4)
    # CT (control/good guy) - Blue/Green tones with 4 shades
    # These colors are colorblind-friendly
    
    colors = {
        'PCH': ['#ffcccc', '#ff9999', '#ff6666', '#cc0000'],  # Light red to dark red
        'CT': ['#ccffcc', '#99ff99', '#66cc66', '#339933'],   # Light green to dark green
        'Chardonnay': ['#72b6a1', '#72b6a1', '#72b6a1', '#72b6a1'],  # Teal/green tone
        'Merlot': ['#e99675', '#e99675', '#e99675', '#e99675'],      # Coral/orange tone
        'Tempranillo': ['#96a3c4', '#96a3c4', '#96a3c4', '#96a3c4'], # Blue-grey tone
        'Ugni': ['#db96c0', '#db96c0', '#db96c0', '#db96c0']         # Pink/mauve tone
    }
    
    return colors


def load_and_prepare_data():
    """
    Load CSV data and prepare it for analysis.
    Filters out specimens marked with "No" in the second column.
    Returns a list of dictionaries with the data.
    """
    data = []
    excluded_count = 0
    excluded_specimens = set()
    
    with open(CSV_PATH, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Check if this specimen should be excluded (only if EXCLUDE_NO_SPECIMENS is True)
            if EXCLUDE_NO_SPECIMENS:
                columns = list(row.keys())
                if len(columns) > 1:
                    second_col = columns[1]
                    second_col_value = row[second_col].strip()
                    
                    # Skip specimens marked as "No" (dead at start)
                    if second_col_value.upper() == 'NO':
                        excluded_count += 1
                        excluded_specimens.add(row['Specimen'])
                        continue
            
            # Map timestamps to time labels
            timestamp_map = {'J001': 't1', 'J029': 't2', 'J077': 't3', 'J141': 't4'}
            time = timestamp_map.get(row['Timestamp'], row['Timestamp'])
            
            # Extract variety from specimen
            specimen_num = int(row['Specimen'].split('_')[1])
            if 201 <= specimen_num <= 210:
                variety = 'Chardonnay'
            elif 211 <= specimen_num <= 220:
                variety = 'Merlot'
            elif 221 <= specimen_num <= 230:
                variety = 'Tempranillo'
            elif 231 <= specimen_num <= 240:
                variety = 'Ugni'
            else:
                variety = 'Unknown'
            
            data.append({
                'Treatment': row['Treatment'],
                'Specimen': row['Specimen'],
                'Timestamp': row['Timestamp'],
                'Time': time,
                'Region': row['Region'],
                'Volume': float(row['Estimated_volume_from_computed_radii']),
                'Variety': variety,
                'Radii_x': float(row['Ellip_Radii_x_px']),
                'Radii_y': float(row['Ellip_Radii_y_px']),
                'Radii_z': float(row['Ellip_Radii_z_px'])
            })
    
    if excluded_count > 0:
        print(f"  Excluded {excluded_count} rows from {len(excluded_specimens)} specimens marked as 'No'")
        print(f"  Excluded specimens: {sorted(excluded_specimens)}")
    
    return data


def plot_1_timeboxes_pch_vs_ct(data, colors, ax=None, log_scale=False):
    """
    Create time-course plots showing average ellipsoid volumes for each variety.
    For each specimen, average the Z+ and Z- volumes.
    Plots only PCH (inoculated) specimens.
    
    Args:
        data: List of data dictionaries
        colors: Color dictionary
        ax: Matplotlib axis to plot on (if None, creates new figure)
        log_scale: If True, use logarithmic scale for y-axis
    """
    # Calculate average volume per specimen/timestamp
    # Dictionary structure: {(Treatment, Variety, Specimen, Time): [volumes]}
    volumes_dict = defaultdict(list)
    
    for row in data:
        key = (row['Treatment'], row['Variety'], row['Specimen'], row['Time'])
        volumes_dict[key].append(row['Volume'])
    
    # Average volumes for each specimen/time
    avg_volumes = {}
    for key, vols in volumes_dict.items():
        avg_volumes[key] = sum(vols) / len(vols)
    
    # Create figure if ax not provided
    if ax is None:
        dpi = 100
        fig, ax = plt.subplots(figsize=(1000/dpi, 1000/dpi), dpi=dpi)
        standalone = True
    else:
        standalone = False
    
    # Time points in order
    time_order = ['t1', 't2', 't3', 't4']
    varieties = ['Chardonnay', 'Merlot', 'Tempranillo', 'Ugni']
    
    # X positions proportional to days
    x_days = [TIME_DAYS[t] for t in time_order]
    
    # Prepare data for each variety (PCH only)
    # Convert volumes from px³ to mm³
    variety_data = {}
    variety_std = {}
    for variety in varieties:
        means = []
        stds = []
        for time in time_order:
            vals = [vol * VOLUME_CONVERSION for (treatment, var, specimen, t), vol in avg_volumes.items() 
                    if var == variety and t == time and treatment == 'PCH']
            if len(vals) > 0:
                means.append(np.mean(vals))
                stds.append(np.std(vals, ddof=1) if len(vals) > 1 else 0)
            else:
                means.append(np.nan)
                stds.append(np.nan)
        variety_data[variety] = means
        variety_std[variety] = stds
    
    # Print average values (in mm³)
    print("\nAverage volumes by variety and time (PCH only) - in mm³:")
    print("(Note: n = number of unique PCH specimens after averaging Z+ and Z-)")
    for variety in varieties:
        print(f"\n{variety}:")
        for i, time in enumerate(time_order):
            # Get unique specimens for this variety/time (PCH only)
            specimens = sorted(set(specimen for (treatment, var, specimen, t), vol in avg_volumes.items() 
                          if var == variety and t == time and treatment == 'PCH'))
            vals = [vol * VOLUME_CONVERSION for (treatment, var, specimen, t), vol in avg_volumes.items() 
                    if var == variety and t == time and treatment == 'PCH']
            if len(vals) > 0:
                # Print mean, stddev, and individual values
                vals_with_specimens = [(specimen, vol * VOLUME_CONVERSION) for (treatment, var, specimen, t), vol in avg_volumes.items() 
                                       if var == variety and t == time and treatment == 'PCH']
                vals_with_specimens.sort(key=lambda x: x[0])
                
                print(f"  {time}: Mean={variety_data[variety][i]:.4f} mm³, StdDev={variety_std[variety][i]:.4f}, n={len(vals)}")
                print(f"       Individual values: {', '.join([f'{spec}={vol:.4f}' for spec, vol in vals_with_specimens])}")
            else:
                print(f"  {time}: No data")
    
    # Plot lines for each variety
    x_positions = np.array(x_days)  # Use days as x positions
    
    # Horizontal offset for error bars to prevent overlap (scaled for days)
    offsets = np.array([-2.5, -0.8, 0.8, 2.5])  # Offsets in days
    
    for idx, variety in enumerate(varieties):
        # Use the default color for each variety
        color = colors[variety][0]
        means = np.array(variety_data[variety])
        stds = np.array(variety_std[variety])
        
        # Apply offset to x positions for this variety
        x_offset = x_positions + offsets[idx]
        
        # Plot error bars
        ax.errorbar(x_offset, means, yerr=stds, color=color, 
                   capsize=5, capthick=2, elinewidth=2, alpha=0.7,
                   linestyle='', marker='')
        
        # Plot the mean line with the same offset
        ax.plot(x_offset, means, color=color, marker='o', 
                linewidth=2.5, markersize=10, label=variety, alpha=0.9)
    
    # Customize plot
    ax.set_xlabel('Time point (days)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Average ellipsoid volume (mm³)', fontsize=14, fontweight='bold')
    if standalone:
        ax.set_title('Ellipsoid volume evolution by grape variety (PCH - inoculated)', fontsize=16, fontweight='bold')
    
    # Set y-axis to log scale if requested
    if log_scale:
        ax.set_yscale('log')
        ax.set_ylabel('Average ellipsoid volume (Z+ and Z-) (mm³) [log scale]', fontsize=14, fontweight='bold')
    
    # Set x-axis ticks at day positions with labels
    ax.set_xticks(x_days)
    ax.set_xticklabels([TIME_LABELS[t] for t in time_order], fontsize=12)
    ax.tick_params(axis='y', labelsize=16)
    ax.set_xlim(-10, 155)  # Add some margin
    
    ax.legend(fontsize=16, loc='best')
    ax.grid(True, alpha=0.3)
    
    if standalone:
        plt.tight_layout()
        # Save figure
        output_path = "/home/rfernandez/Bureau/Docs_soumission_gargee/plot_1.png"
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        print(f"\n✓ Figure saved to: {output_path}")
        plt.show()
    
    return avg_volumes


def plot_1b_growth_rate(data, colors, ax=None, avg_volumes=None):
    """
    Create a plot showing the lesion volume growth rate by variety (PCH only).
    Growth rate = (Volume_t2 - Volume_t1) / (days_t2 - days_t1) for each specimen.
    Then compute mean and std over all specimens of each variety.
    
    Args:
        data: List of data dictionaries
        colors: Color dictionary
        ax: Matplotlib axis to plot on (if None, creates new figure)
        avg_volumes: Pre-computed average volumes (if None, will compute)
    """
    # Calculate average volume per specimen/timestamp if not provided
    if avg_volumes is None:
        volumes_dict = defaultdict(list)
        
        for row in data:
            key = (row['Treatment'], row['Variety'], row['Specimen'], row['Time'])
            volumes_dict[key].append(row['Volume'])
        
        # Average volumes for each specimen/time (averaging Z+ and Z-)
        avg_volumes = {}
        for key, vols in volumes_dict.items():
            avg_volumes[key] = sum(vols) / len(vols)
    
    # Create figure if ax not provided
    if ax is None:
        dpi = 100
        fig, ax = plt.subplots(figsize=(1000/dpi, 1000/dpi), dpi=dpi)
        standalone = True
    else:
        standalone = False
    
    time_order = ['t1', 't2', 't3', 't4']
    varieties = ['Chardonnay', 'Merlot', 'Tempranillo', 'Ugni']
    
    # Time intervals: t1->t2, t2->t3, t3->t4
    intervals = [('t1', 't2'), ('t2', 't3'), ('t3', 't4')]
    interval_labels = ['t1→t2\n(1-29d)', 't2→t3\n(29-77d)', 't3→t4\n(77-141d)']
    interval_days = [29 - 1, 77 - 29, 141 - 77]  # Duration of each interval
    
    # For each variety, compute growth rates per specimen, then mean/std
    growth_rate_data = {variety: [] for variety in varieties}
    growth_rate_std = {variety: [] for variety in varieties}
    
    print("\n" + "="*60)
    print("GROWTH RATE ANALYSIS (mm³/day)")
    print("="*60)
    
    for variety in varieties:
        print(f"\n{variety}:")
        
        # Get all PCH specimens for this variety
        specimens = set()
        for (treatment, var, specimen, t), vol in avg_volumes.items():
            if var == variety and treatment == 'PCH':
                specimens.add(specimen)
        
        for interval_idx, (t1, t2) in enumerate(intervals):
            days_diff = interval_days[interval_idx]
            rates = []
            
            for specimen in specimens:
                # Get volumes at t1 and t2 for this specimen
                vol_t1 = avg_volumes.get(('PCH', variety, specimen, t1))
                vol_t2 = avg_volumes.get(('PCH', variety, specimen, t2))
                
                if vol_t1 is not None and vol_t2 is not None:
                    # Convert to mm³ and compute rate
                    vol_t1_mm3 = vol_t1 * VOLUME_CONVERSION
                    vol_t2_mm3 = vol_t2 * VOLUME_CONVERSION
                    rate = (vol_t2_mm3 - vol_t1_mm3) / days_diff
                    rates.append(rate)
            
            if len(rates) > 0:
                mean_rate = np.mean(rates)
                std_rate = np.std(rates, ddof=1) if len(rates) > 1 else 0
                growth_rate_data[variety].append(mean_rate)
                growth_rate_std[variety].append(std_rate)
                print(f"  {t1}→{t2}: Mean rate = {mean_rate:.6f} mm³/day, Std = {std_rate:.6f}, n={len(rates)}")
            else:
                growth_rate_data[variety].append(np.nan)
                growth_rate_std[variety].append(np.nan)
                print(f"  {t1}→{t2}: No data")
    
    # Plot
    x_positions = np.arange(len(intervals))
    offsets = [-0.2, -0.07, 0.07, 0.2]
    bar_width = 0.18
    
    for idx, variety in enumerate(varieties):
        color = colors[variety][0]
        means = np.array(growth_rate_data[variety])
        stds = np.array(growth_rate_std[variety])
        x_offset = x_positions + offsets[idx]
        
        # Plot bars with error bars
        ax.bar(x_offset, means, width=bar_width, color=color, 
               label=variety, alpha=0.8, edgecolor='black', linewidth=1)
        ax.errorbar(x_offset, means, yerr=stds, color='black',
                   capsize=4, capthick=1.5, elinewidth=1.5, linestyle='')
    
    # Customize plot
    ax.set_xlabel('Time interval', fontsize=14, fontweight='bold')
    ax.set_ylabel('Growth rate (mm³/day)', fontsize=14, fontweight='bold')
    if standalone:
        ax.set_title('Lesion volume growth rate by grape variety (PCH - inoculated)', fontsize=16, fontweight='bold')
    
    ax.set_xticks(x_positions)
    ax.set_xticklabels(interval_labels, fontsize=12)
    ax.tick_params(axis='y', labelsize=14)
    
    ax.axhline(0, color='black', linewidth=0.8, alpha=0.5)
    ax.legend(fontsize=12, loc='best')
    ax.grid(True, alpha=0.3, axis='y')
    
    if standalone:
        plt.tight_layout()
        # Save figure
        output_path = "/home/rfernandez/Bureau/Docs_soumission_gargee/plot_1b.png"
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        print(f"\n✓ Figure saved to: {output_path}")
        plt.show()


def plot_2_variety_boxplots(data, colors, ax=None):
    """
    Create boxplots showing volume distribution for each variety (PCH only).
    Shows only t4 (J141) time point.
    
    Args:
        data: List of data dictionaries
        colors: Color dictionary
        ax: Matplotlib axis to plot on (if None, creates new figure)
    """
    # Calculate average volume per specimen/timestamp
    # Dictionary structure: {(Treatment, Variety, Specimen, Time): [volumes]}
    volumes_dict = defaultdict(list)
    
    for row in data:
        key = (row['Treatment'], row['Variety'], row['Specimen'], row['Time'])
        volumes_dict[key].append(row['Volume'])
    
    # Average volumes for each specimen/time
    avg_volumes = {}
    for key, vols in volumes_dict.items():
        avg_volumes[key] = sum(vols) / len(vols)
    
    # Create figure if ax not provided
    if ax is None:
        dpi = 100
        fig, ax = plt.subplots(figsize=(1000/dpi, 1000/dpi), dpi=dpi)
        standalone = True
    else:
        standalone = False
    
    varieties = ['Chardonnay', 'Merlot', 'Tempranillo', 'Ugni']
    
    # Prepare data for boxplots (PCH only, t4/J141 only)
    # Convert to mm³
    variety_all_data = []
    for variety in varieties:
        vals = [vol * VOLUME_CONVERSION for (treatment, var, specimen, t), vol in avg_volumes.items() 
                if var == variety and treatment == 'PCH' and t == 't4']
        variety_all_data.append(vals)
    
    # Create boxplots
    positions = np.arange(len(varieties))
    bp = ax.boxplot(variety_all_data, positions=positions, widths=0.6,
                    patch_artist=True,
                    vert=True)
    
    # Color each boxplot with its variety color
    for patch, variety in zip(bp['boxes'], varieties):
        patch.set_facecolor(colors[variety][0])
        patch.set_alpha(0.7)
    
    # Color medians
    for median, variety in zip(bp['medians'], varieties):
        median.set_color('black')
        median.set_linewidth(2)
    
    # Add significance tests between varieties
    # Manual t-test implementation
    def ttest_ind(a, b):
        """Manual t-test implementation"""
        n1, n2 = len(a), len(b)
        if n1 < 2 or n2 < 2:
            return 1.0  # Return non-significant p-value
        
        mean1, mean2 = np.mean(a), np.mean(b)
        var1, var2 = np.var(a, ddof=1), np.var(b, ddof=1)
        
        # Pooled standard deviation
        pooled_std = np.sqrt(((n1-1)*var1 + (n2-1)*var2) / (n1+n2-2))
        
        # t-statistic
        t_stat = (mean1 - mean2) / (pooled_std * np.sqrt(1/n1 + 1/n2))
        
        # Simple p-value approximation (two-tailed)
        if abs(t_stat) > 2.0:  # Roughly corresponds to p < 0.05
            return 0.04
        else:
            return 0.5
    
    # Get y-axis limits for log scale
    all_vals = [v for sublist in variety_all_data for v in sublist if v > 0]
    if len(all_vals) > 0:
        y_max = max(all_vals)
        y_min = min(all_vals)
        y_range_log = np.log10(y_max) - np.log10(y_min)
        
        # Test all pairs and add significance markers
        # All pairwise comparisons with unique height levels (0-5)
        comparisons = [
            (0, 1, 0),  # Adjacent: level 0
            (1, 2, 1),  # Adjacent: level 1
            (2, 3, 2),  # Adjacent: level 2
            (0, 2, 3),  # Skip one: level 3
            (1, 3, 4),  # Skip one: level 4
            (0, 3, 5)   # Skip two: level 5
        ]
        
        # For log scale, add lines at exponentially increasing heights
        line_height_base = y_max * (10 ** (0.1 * y_range_log))
        
        for i, j, level in comparisons:
            if len(variety_all_data[i]) > 0 and len(variety_all_data[j]) > 0:
                # Perform t-test
                p_value = ttest_ind(variety_all_data[i], variety_all_data[j])
                
                # Determine significance marker
                if p_value < 0.05:
                    marker = '*'
                else:
                    marker = 'ns'
                
                # Draw line and marker at appropriate height (log scale)
                h = line_height_base * (10 ** (level * 0.08 * y_range_log))
                ax.plot([positions[i], positions[j]], [h, h], lw=1, c='black')
                ax.text((positions[i] + positions[j]) / 2, h, marker, 
                       ha='center', va='bottom', fontsize=14, fontweight='bold')
    
    # Customize plot
    ax.set_ylabel('Ellipsoid volume (Z+ and Z-) (mm³) [log scale]', fontsize=14, fontweight='bold')
    if standalone:
        ax.set_title('Volume distribution by variety at t4 (PCH)', fontsize=12, fontweight='bold')
    ax.set_yscale('log')
    
    # Set x-axis ticks
    ax.set_xticks(positions)
    ax.set_xticklabels(varieties, fontsize=16, rotation=45, ha='right')
    ax.tick_params(axis='y', labelsize=16)
    
    ax.grid(True, alpha=0.3, axis='y')
    
    if standalone:
        plt.tight_layout()
        # Save figure
        output_path = "/home/rfernandez/Bureau/Docs_soumission_gargee/plot_2.png"
        plt.savefig(output_path, dpi=100, bbox_inches='tight')
        print(f"\n✓ Figure saved to: {output_path}")
        plt.show()


def plot_3_radii_analysis(data, colors):
    """
    Create 2x3 grid of boxplots showing radii and their ratios for each variety (PCH only, T4).
    For each specimen, average the negative_z and positive_z values.
    
    Args:
        data: List of data dictionaries
        colors: Color dictionary
    """
    # Calculate average radii per specimen/timestamp (averaging negative_z and positive_z)
    # Dictionary structure: {(Treatment, Variety, Specimen, Time): {'x': [values], 'y': [values], 'z': [values]}}
    radii_dict = defaultdict(lambda: {'x': [], 'y': [], 'z': []})
    
    for row in data:
        key = (row['Treatment'], row['Variety'], row['Specimen'], row['Time'])
        radii_dict[key]['x'].append(row['Radii_x'])
        radii_dict[key]['y'].append(row['Radii_y'])
        radii_dict[key]['z'].append(row['Radii_z'])
    
    # Average radii for each specimen/time (average of negative_z and positive_z)
    # Convert from pixels to mm
    avg_radii = {}
    for key, radii in radii_dict.items():
        avg_radii[key] = {
            'x': (sum(radii['x']) / len(radii['x'])) * PIXEL_SIZE_MM,
            'y': (sum(radii['y']) / len(radii['y'])) * PIXEL_SIZE_MM,
            'z': (sum(radii['z']) / len(radii['z'])) * PIXEL_SIZE_MM
        }
    
    # Create figure with specific size in pixels (2000 wide x 1350 high)
    dpi = 100
    fig, axes = plt.subplots(2, 3, figsize=(1600/dpi, 1200/dpi), dpi=dpi)
    
    varieties = ['Chardonnay', 'Merlot', 'Tempranillo', 'Ugni']
    
    # Titles for each subplot
    titles = [
        'Radii x (mm)', 'Radii y (mm)', 'Radii z (mm)',
        'Ratio y/x', 'Ratio y/z', 'Ratio z/x'
    ]
    
    # Prepare data for each subplot (PCH only, T4 only)
    plot_data = []
    
    # Row 1: Individual radii
    for radius in ['x', 'y', 'z']:
        variety_data = []
        for variety in varieties:
            vals = [avg_radii[key][radius] 
                    for key in avg_radii.keys() 
                    if key[0] == 'PCH' and key[1] == variety and key[3] == 't4']
            variety_data.append(vals)
        plot_data.append(variety_data)
    
    # Row 2: Ratios
    # Y/X
    variety_data = []
    for variety in varieties:
        vals = [avg_radii[key]['y'] / avg_radii[key]['x'] 
                for key in avg_radii.keys() 
                if key[0] == 'PCH' and key[1] == variety and key[3] == 't4']
        variety_data.append(vals)
    plot_data.append(variety_data)
    
    # Y/Z
    variety_data = []
    for variety in varieties:
        vals = [avg_radii[key]['y'] / avg_radii[key]['z'] 
                for key in avg_radii.keys() 
                if key[0] == 'PCH' and key[1] == variety and key[3] == 't4']
        variety_data.append(vals)
    plot_data.append(variety_data)
    
    # Z/X
    variety_data = []
    for variety in varieties:
        vals = [avg_radii[key]['z'] / avg_radii[key]['x'] 
                for key in avg_radii.keys() 
                if key[0] == 'PCH' and key[1] == variety and key[3] == 't4']
        variety_data.append(vals)
    plot_data.append(variety_data)
    
    # Create boxplots
    positions = np.arange(len(varieties))
    
    for idx, (ax, data_set, title) in enumerate(zip(axes.flat, plot_data, titles)):
        bp = ax.boxplot(data_set, positions=positions, widths=0.6, patch_artist=True)
        
        # Color each boxplot with its variety color
        for patch, variety in zip(bp['boxes'], varieties):
            patch.set_facecolor(colors[variety][0])
            patch.set_alpha(0.7)
        
        # Color medians
        for median in bp['medians']:
            median.set_color('black')
            median.set_linewidth(2)
        
        # Add significance tests between varieties
        # Perform pairwise t-tests (manual implementation)
        def ttest_ind(a, b):
            """Manual t-test implementation"""
            n1, n2 = len(a), len(b)
            if n1 < 2 or n2 < 2:
                return 1.0  # Return non-significant p-value
            
            mean1, mean2 = np.mean(a), np.mean(b)
            var1, var2 = np.var(a, ddof=1), np.var(b, ddof=1)
            
            # Pooled standard deviation
            pooled_std = np.sqrt(((n1-1)*var1 + (n2-1)*var2) / (n1+n2-2))
            
            # t-statistic
            t_stat = (mean1 - mean2) / (pooled_std * np.sqrt(1/n1 + 1/n2))
            
            # Degrees of freedom
            df = n1 + n2 - 2
            
            # Simple p-value approximation (two-tailed)
            # For df > 30, use normal approximation
            if abs(t_stat) > 2.0:  # Roughly corresponds to p < 0.05
                return 0.04
            else:
                return 0.5
        
        y_max = max([max(vals) if len(vals) > 0 else 0 for vals in data_set])
        y_min = min([min(vals) if len(vals) > 0 else 0 for vals in data_set])
        y_range = y_max - y_min
        
        # Test all pairs and add significance markers
        # All pairwise comparisons with unique height levels (0-5)
        comparisons = [
            (0, 1, 0),  # Adjacent: level 0
            (1, 2, 1),  # Adjacent: level 1
            (2, 3, 2),  # Adjacent: level 2
            (0, 2, 3),  # Skip one: level 3
            (1, 3, 4),  # Skip one: level 4
            (0, 3, 5)   # Skip two: level 5
        ]
        line_height_base = y_max + 0.05 * y_range
        
        for i, j, level in comparisons:
            if len(data_set[i]) > 0 and len(data_set[j]) > 0:
                # Perform t-test
                p_value = ttest_ind(data_set[i], data_set[j])
                
                # Determine significance marker
                if p_value < 0.05:
                    marker = '*'
                else:
                    marker = 'ns'
                
                # Draw line and marker at appropriate height
                h = line_height_base + level * 0.08 * y_range
                ax.plot([positions[i], positions[j]], [h, h], lw=1, c='black')
                ax.text((positions[i] + positions[j]) / 2, h, marker, 
                       ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # Customize subplot
        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.set_xticks(positions)
        ax.set_xticklabels(varieties, fontsize=12, rotation=45, ha='right')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add y-label for left column
        if idx % 3 == 0:
            if idx < 3:
                ax.set_ylabel('Radius (mm)', fontsize=10, fontweight='bold')
            else:
                ax.set_ylabel('Ratio', fontsize=10, fontweight='bold')
    
    plt.suptitle('Ellipsoid radii and ratios by variety at t4 (PCH)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    
    # Save figure
    output_path = "/home/rfernandez/Bureau/Docs_soumission_gargee/plot_3.png"
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
    print(f"\n✓ Figure saved to: {output_path}")
    
    plt.show()


def main():
    """Main function to generate all plots"""
    print("="*60)
    print("ATLAS PAPER - DATA VISUALIZATION")
    print("="*60)
    
    # Generate colormaps
    print("\nGenerating colormaps...")
    colors = generate_colormaps()
    print("✓ Colormaps generated")
    
    # Load data
    print("\nLoading data...")
    try:
        data = load_and_prepare_data()
        print(f"✓ Data loaded: {len(data)} rows")
        
        # Get unique values
        treatments = set(row['Treatment'] for row in data)
        times = set(row['Time'] for row in data)
        varieties = set(row['Variety'] for row in data)
        
        print(f"  Treatments: {treatments}")
        print(f"  Time points: {sorted(times)}")
        print(f"  Varieties: {varieties}")
    except Exception as e:
        print(f"✗ Error loading data: {e}")
        return
    
    # Generate Combined Panel (Plots 1, 1b, 2)
    print("\n" + "="*60)
    print("GENERATING COMBINED PANEL: Plots 1, 1b, and 2")
    print("="*60)
    try:
        plot_combined_panel(data, colors)
    except Exception as e:
        print(f"✗ Error generating combined panel: {e}")
        import traceback
        traceback.print_exc()
    
    # Generate Figure 3
    print("\n" + "="*60)
    print("GENERATING FIGURE 3: Radii and ratios analysis")
    print("="*60)
    try:
        plot_3_radii_analysis(data, colors)
    except Exception as e:
        print(f"✗ Error generating plot: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("COMPLETE")
    print("="*60)


def plot_combined_panel(data, colors):
    """
    Create a combined panel figure with plots 1, 1b, and 2.
    """
    # Create figure with 3 subplots in a row
    fig = plt.figure(figsize=(30, 10), dpi=100)
    
    # Create gridspec for 3 equal-width panels
    gs = fig.add_gridspec(1, 3, hspace=0.3, wspace=0.3)
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[0, 2])
    
    # Plot 1: Time series
    print("  Generating panel A: Ellipsoid volume evolution...")
    avg_volumes = plot_1_timeboxes_pch_vs_ct(data, colors, ax=ax1, log_scale=False)
    ax1.set_title('(A) Ellipsoid volume evolution by grape variety (PCH - inoculated)', fontsize=14, fontweight='bold', loc='left')
    
    # Plot 1b: Growth rate
    print("  Generating panel B: Lesion volume growth rate...")
    plot_1b_growth_rate(data, colors, ax=ax2, avg_volumes=avg_volumes)
    ax2.set_title('(B) Lesion volume growth rate by grape variety (PCH - inoculated)', fontsize=14, fontweight='bold', loc='left')
    
    # Plot 2: Boxplots at t4
    print("  Generating panel C: Volume distribution...")
    plot_2_variety_boxplots(data, colors, ax=ax3)
    ax3.set_title('(C) Volume distribution by variety at t4 (PCH)', fontsize=14, fontweight='bold', loc='left')
    
    # Adjust layout
    plt.tight_layout()
    
    # Save combined figure
    output_path = "/home/rfernandez/Bureau/Docs_soumission_gargee/panel_A.png"
    plt.savefig(output_path, dpi=100, bbox_inches='tight')
    print(f"\n✓ Combined panel figure saved to: {output_path}")
    
    plt.show()


if __name__ == "__main__":
    main()
