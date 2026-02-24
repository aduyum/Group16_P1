import pandas as pd
import glob
import os
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
PLOT_DIR = os.path.join(PROJECT_ROOT, "plots")
os.makedirs(PLOT_DIR, exist_ok=True)

def load_data(site, mode_pattern, label):
    search_path = os.path.join(DATA_DIR, f"results_{site}_{mode_pattern}_*.csv")
    files = glob.glob(search_path)
    data = []
    for f in files:
        try:
            df = pd.read_csv(f)
            if 'PACKAGE_ENERGY (J)' in df.columns:
                total_joules = df['PACKAGE_ENERGY (J)'].max() - df['PACKAGE_ENERGY (J)'].min()
                if total_joules > 10: 
                    data.append({'Website': site, 'Mode': label, 'Joules': total_joules, 'File': f})
        except:
            pass
    return pd.DataFrame(data)

sites = ['lifehacker', 'dailymail', 'amazon']
site_labels = {
    'lifehacker': 'Lifehacker (Tech Blog)',
    'dailymail': 'DailyMail (News Portal)',
    'amazon': 'Amazon (E-commerce)', 
}

# ================= DATA LOADING =================
all_data_list = []
for site in sites:
    all_data_list.append(load_data(site, "clean", "Clean (Ads)"))
    all_data_list.append(load_data(site, "adblock", "Adblock (uBlock)"))

all_data = pd.concat(all_data_list, ignore_index=True)
all_data['Website_Label'] = all_data['Website'].map(site_labels)

# ================= STATISTICAL ANALYSIS =================
print(f"{'WEBSITE':<25} | {'CLEAN (J)':<10} | {'BLOCK (J)':<10} | {'SAVINGS':<10} | {'P-VALUE':<10}")
print("-" * 75)

stats_results = []
for site in sites:
    subset = all_data[all_data['Website'] == site]
    clean = subset[subset['Mode'] == 'Clean (Ads)']['Joules']
    block = subset[subset['Mode'] == 'Adblock (uBlock)']['Joules']
    
    if len(clean) > 0 and len(block) > 0:
        mean_c = clean.mean()
        mean_b = block.mean()
        savings = ((mean_c - mean_b) / mean_c) * 100
        t_stat, p_val = stats.ttest_ind(clean, block, equal_var=False)
        
        print(f"{site_labels[site]:<25} | {mean_c:<10.2f} | {mean_b:<10.2f} | {savings:<9.1f}% | {p_val:.4e}")
        
        stats_results.append({
            'Website': site_labels[site], 'Mean_Clean_J': mean_c,
            'Mean_Adblock_J': mean_b, 'Savings_Pct': savings, 'P_Value': p_val
        })

pd.DataFrame(stats_results).to_csv(os.path.join(PLOT_DIR, "summary_stats.csv"), index=False)

# ================= COLOR SETUP =================
# Defining exact colors to ensure Boxplot matches Line Plot
# Teal for Clean, Orange for Adblock
custom_palette = {"Clean (Ads)": "#66c2a5", "Adblock (uBlock)": "#fc8d62"}

# ================= PLOT 1: BOXPLOT WITH DOTS =================
plt.figure(figsize=(12, 6))

# 1. The Boxplot (Distribution)
sns.boxplot(x='Website_Label', y='Joules', data=all_data, hue='Mode', 
            palette=custom_palette, order=[site_labels[s] for s in sites],
            linewidth=1.5, fliersize=0) # Hide outliers in boxplot, we show them in stripplot

# 2. The Stripplot (Actual Data Points) - Adds scientific credibility
sns.stripplot(x='Website_Label', y='Joules', data=all_data, hue='Mode', 
              palette=custom_palette, order=[site_labels[s] for s in sites],
              dodge=True, jitter=True, alpha=0.6, edgecolor='black', linewidth=0.5)

# Fix legend (remove duplicate entries from stripplot)
handles, labels = plt.gca().get_legend_handles_labels()
plt.legend(handles[0:2], labels[0:2], title="Mode", loc='upper right')

plt.title("Software Energy Consumption Comparison (n=20 per group)")
plt.ylabel("Total Energy (Joules)")
plt.xlabel("")
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, "energy_boxplot.png"))

# ================= PLOT 2: POWER OVER TIME GRID =================
def get_power_series(file_path):
    df = pd.read_csv(file_path)
    df['Power_W'] = df['PACKAGE_ENERGY (J)'].diff() / (df['Time'].diff() / 1000.0)
    return df['Power_W'].iloc[1:].rolling(window=10).mean()

fig, axes = plt.subplots(3, 1, figsize=(12, 12), sharex=True, sharey=True)

for i, site in enumerate(sites):
    ax = axes[i]
    subset = all_data[all_data['Website'] == site]
    
    for mode in ['Clean (Ads)', 'Adblock (uBlock)']:
        mode_data = subset[subset['Mode'] == mode]
        if not mode_data.empty:
            mean_joules = mode_data['Joules'].mean()
            representative_file = mode_data.iloc[(mode_data['Joules'] - mean_joules).abs().argsort()[:1]]['File'].values[0]
            
            # Create a Time Axis (Assuming ~200ms sampling rate from EnergiBridge default)
            power_data = get_power_series(representative_file)
            time_axis = np.arange(len(power_data)) * 0.2 
            
            ax.plot(time_axis, power_data.values, label=mode, color=custom_palette[mode], linewidth=1.5)
            
    ax.set_title(site_labels[site])
    ax.set_ylim(0, 60)
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.3)
    ax.set_ylabel("Power (Watts)")

axes[2].set_xlabel("Time (Seconds)")
plt.suptitle("Instantaneous Power Draw During 60s Scroll", y=0.99)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, "power_over_time.png"))

print("\nAnalysis complete. Check 'plots' folder for images and 'summary_stats.csv'.")