import os
import csv
import math

# Configuration
data_dir = "/home/rfernandez/Bureau/A_Test/Gargee/paper_1_expe_xylem_rays/ResTemp"

# Storage for all angles
angles_before = []  # Cartesian (lines 2-15)
angles_after = []   # Polar (lines 16-29)
x_positions_before = []  # X positions for before transformation
x_positions_after = []    # X positions for after transformation

# Process all CSV files
for filename in os.listdir(data_dir):
    if filename.endswith('.csv'):
        filepath = os.path.join(data_dir, filename)
        
        with open(filepath, 'r') as f:
            reader = csv.reader(f)
            lines = list(reader)
            
            # Skip header, process lines 2-15 (index 1-14) for before
            for i in range(1, 15):
                if i < len(lines):
                    row = lines[i]
                    if len(row) >= 13:
                        angle = float(row[12])  # 13th column (0-indexed: 12)
                        angles_before.append(angle)
                        # Get x position for before data
                        if len(row) >= 9:
                            try:
                                x_pos = float(row[6]) + float(row[8]) / 2
                                x_positions_before.append(x_pos)
                            except:
                                x_positions_before.append(0)
            
            # Process lines 16-29 (index 15-28) for after
            for i in range(15, 29):
                if i < len(lines):
                    row = lines[i]
                    if len(row) >= 13:
                        angle = float(row[12])  # 13th column
                        angles_after.append(angle)
                        # Assuming x position is in column 1 (adjust if needed)
                        if len(row) >= 9:
                            try:
                                x_pos = float(row[6]) + float(row[8]) / 2
                                x_positions_after.append(x_pos)
                            except:
                                x_positions_after.append(0)

# Statistics function
def compute_stats(angles, label):
    n = len(angles)
    if n == 0:
        print(f"\n{label}: No data")
        return
    
    mean_angle = sum(angles) / n
    variance = sum((a - mean_angle)**2 for a in angles) / n
    std_dev = math.sqrt(variance)
    
    # Deviation from vertical (90 degrees)
    deviations = [abs(a - 90) for a in angles]
    mean_deviation = sum(deviations) / n
    
    print(f"\n{label}:")
    print(f"  Count: {n}")
    print(f"  Mean angle: {mean_angle:.2f}°")
    print(f"  Std deviation: {std_dev:.2f}°")
    print(f"  Mean deviation from vertical (90°): {mean_deviation:.2f}°")
    print(f"  Min: {min(angles):.2f}°, Max: {max(angles):.2f}°")

# Display statistics
print("="*60)
print("ANGLE DISTRIBUTION ANALYSIS")
print("="*60)

compute_stats(angles_before, "BEFORE transformation (Cartesian)")
compute_stats(angles_after, "AFTER transformation (Polar)")

# Analyze trend with x position
if len(angles_after) == len(x_positions_after) and len(angles_after) > 0:
    print("\n" + "="*60)
    print("TREND ANALYSIS: Angle vs X Position (After transformation)")
    print("="*60)
    
    # Sort by x position
    paired = sorted(zip(x_positions_after, angles_after))
    
    # Divide into bins (e.g., 3 bins: low, mid, high x)
    n_bins = 3
    bin_size = len(paired) // n_bins
    
    for bin_idx in range(n_bins):
        start_idx = bin_idx * bin_size
        end_idx = start_idx + bin_size if bin_idx < n_bins - 1 else len(paired)
        
        bin_data = paired[start_idx:end_idx]
        bin_x = [x for x, _ in bin_data]
        bin_angles = [a for _, a in bin_data]
        
        if bin_angles:
            mean_x = sum(bin_x) / len(bin_x)
            mean_angle = sum(bin_angles) / len(bin_angles)
            mean_dev = sum(abs(a - 90) for a in bin_angles) / len(bin_angles)
            
            print(f"\nBin {bin_idx + 1} (n={len(bin_angles)}):")
            print(f"  X range: [{min(bin_x):.2f}, {max(bin_x):.2f}]")
            print(f"  Mean X: {mean_x:.2f}")
            print(f"  Mean angle: {mean_angle:.2f}°")
            print(f"  Mean deviation from 90°: {mean_dev:.2f}°")

# Binning for BEFORE transformation
print("\n" + "="*60)
print("ANGLE DISTRIBUTION BINNING - BEFORE transformation")
print("="*60)

bin_edges = [0, 30, 60, 90, 120, 150, 180]
bin_counts_before = [0] * (len(bin_edges) - 1)
bin_labels = []

for i in range(len(bin_edges) - 1):
    bin_labels.append(f"{bin_edges[i]}-{bin_edges[i+1]}°")

for angle in angles_before:
    for i in range(len(bin_edges) - 1):
        if bin_edges[i] <= angle < bin_edges[i+1]:
            bin_counts_before[i] += 1
            break
    else:  # angle == 180
        if angle == 180:
            bin_counts_before[-1] += 1

print("\nAngle bins (BEFORE):")
for label, count in zip(bin_labels, bin_counts_before):
    percentage = (count / len(angles_before) * 100) if angles_before else 0
    print(f"  {label}: {count} ({percentage:.1f}%)")

# Binning for AFTER transformation
print("\n" + "="*60)
print("ANGLE DISTRIBUTION BINNING - AFTER transformation")
print("="*60)

bin_counts_after = [0] * (len(bin_edges) - 1)

for angle in angles_after:
    for i in range(len(bin_edges) - 1):
        if bin_edges[i] <= angle < bin_edges[i+1]:
            bin_counts_after[i] += 1
            break
    else:  # angle == 180
        if angle == 180:
            bin_counts_after[-1] += 1

print("\nAngle bins (AFTER):")
for label, count in zip(bin_labels, bin_counts_after):
    percentage = (count / len(angles_after) * 100) if angles_after else 0
    print(f"  {label}: {count} ({percentage:.1f}%)")

# Plotting
import matplotlib.pyplot as plt
import numpy as np

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 14))

# Plot 1: BEFORE transformation
ax1.hist(angles_before, bins=30, color='steelblue', alpha=0.7, edgecolor='black')
ax1.axvline(x=90, color='red', linestyle='--', linewidth=2, label='Vertical (90°)')
ax1.set_xlabel('Angle (degrees)', fontsize=12)
ax1.set_ylabel(' ', fontsize=12)
ax1.set_title('', fontsize=14, fontweight='bold')
ax1.legend()
ax1.grid(True, alpha=0.3)
ax1.set_xlim(30, 150)

# Plot 2: AFTER transformation
ax2.hist(angles_after, bins=30, color='darkgreen', alpha=0.7, edgecolor='black')
ax2.axvline(x=90, color='red', linestyle='--', linewidth=2, label='Vertical (90°)')
ax2.set_xlabel('Angle (degrees)', fontsize=12)
ax2.set_ylabel(' ', fontsize=12)
ax2.set_title('', fontsize=14, fontweight='bold')
ax2.legend()
ax2.grid(True, alpha=0.3)
ax2.set_xlim(30, 150)

plt.tight_layout()
plt.show()

# Sliding average plots
def compute_sliding_average(x_positions, angles, window_size=20):
    """Compute sliding average of angles based on sorted x positions"""
    if len(x_positions) != len(angles) or len(x_positions) == 0:
        return [], []
    
    # Sort by x position
    paired = sorted(zip(x_positions, angles))
    x_sorted = [x for x, _ in paired]
    angles_sorted = [a for _, a in paired]
    
    x_avg = []
    angle_avg = []
    
    for i in range(len(x_sorted)):
        # Define window around current point
        start_idx = max(0, i - window_size // 2)
        end_idx = min(len(x_sorted), i + window_size // 2 + 1)
        
        # Compute average
        window_angles = angles_sorted[start_idx:end_idx]
        window_x = x_sorted[start_idx:end_idx]
        
        x_avg.append(sum(window_x) / len(window_x))
        angle_avg.append(sum(window_angles) / len(window_angles))
    
    return x_avg, angle_avg

# Create sliding average plots
fig2, (ax3, ax4) = plt.subplots(2, 1, figsize=(8, 14))

# Sliding average for BEFORE transformation
if len(x_positions_before) == len(angles_before) and len(angles_before) > 0:
    x_avg_before, angle_avg_before = compute_sliding_average(x_positions_before, angles_before, window_size=20)
    
    # Sort data for scatter plot
    paired_before = sorted(zip(x_positions_before, angles_before))
    x_before_sorted = [x for x, _ in paired_before]
    angles_before_sorted = [a for _, a in paired_before]
    
    ax3.scatter(x_before_sorted, angles_before_sorted, alpha=0.73, s=20, color='steelblue', label='Data points')
    ax3.plot(x_avg_before, angle_avg_before, color='darkblue', linewidth=2.5, label='Sliding average (window=20)')
    ax3.axhline(y=90, color='red', linestyle='--', linewidth=2, label='Vertical (90°)')
    ax3.axvline(x=9.08, color='black', linestyle='--', linewidth=2, label='X image center')
    ax3.set_xlabel('X Position', fontsize=12)
    ax3.set_ylabel('Angle (degrees)', fontsize=12)
    ax3.set_title('', fontsize=14, fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    ax3.set_ylim(30, 150)

# Sliding average for AFTER transformation
if len(x_positions_after) == len(angles_after) and len(angles_after) > 0:
    x_avg_after, angle_avg_after = compute_sliding_average(x_positions_after, angles_after, window_size=20)
    
    # Sort data for scatter plot
    paired_after = sorted(zip(x_positions_after, angles_after))
    x_after_sorted = [x for x, _ in paired_after]
    angles_after_sorted = [a for _, a in paired_after]
    
    ax4.scatter(x_after_sorted, angles_after_sorted, alpha=0.73, s=20, color='lightgreen', label='Data points')
    ax4.plot(x_avg_after, angle_avg_after, color='darkgreen', linewidth=2.5, label='Sliding average (window=20)')
    ax4.axhline(y=90, color='red', linestyle='--', linewidth=2, label='Vertical (90°)')
    ax4.axvline(x=5.62, color='black', linestyle='--', linewidth=2, label='X image center')
    ax4.set_xlabel('X Position', fontsize=12)
    ax4.set_ylabel('Angle (degrees)', fontsize=12)
    ax4.set_title('', fontsize=14, fontweight='bold')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    ax4.set_ylim(30, 150)

plt.tight_layout()
plt.show()

print("\n" + "="*60)