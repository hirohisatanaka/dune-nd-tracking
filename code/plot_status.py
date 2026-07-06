import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from dateutil.relativedelta import relativedelta
import numpy as np
from matplotlib.colors import Normalize, LinearSegmentedColormap
from matplotlib.cm import ScalarMappable
import re


# ============================================================
# Configuration
# ============================================================
# Define markers for different status files
FILE_MARKERS = ['o', 's', 'D', '^', 'v', 'P', '*', 'X']
# o = circle, s = square, D = diamond, ^ = triangle up, 
# v = triangle down, P = plus, * = star, X = x

# Define colors for different status files
FILE_COLORS = ['blue', 'green', 'orange', 'purple', 'brown', 'pink']

# Map color names to colormaps
FILE_CMAPS = {
    'blue': plt.cm.Blues,
    'green': plt.cm.Greens,
    'orange': plt.cm.Oranges,
    'purple': plt.cm.Purples,
    'brown': plt.cm.YlOrBr,
    'pink': plt.cm.RdPu
}


# ============================================================
# Data Loading Functions
# ============================================================

def load_csv_file(status_file):
    """
    Load a CSV file and strip whitespace from column names.
    
    Args:
        status_file: Path to the CSV file
        
    Returns:
        DataFrame with stripped column names, or None if error
    """
    try:
        df = pd.read_csv(status_file)
        df.columns = df.columns.str.strip()
        return df
    except Exception as e:
        print(f"  ERROR reading {status_file}: {e}")
        return None


def is_full_schedule_file(df):
    """
    Check if the DataFrame is a full schedule file (has WBS column).
    
    Args:
        df: DataFrame to check
        
    Returns:
        True if it's a full schedule file, False otherwise
    """
    return 'WBS' in df.columns


def get_date_column(df):
    """
    Determine which column contains the finish date.
    
    Args:
        df: DataFrame to check
        
    Returns:
        Column name for finish date, or None if not found
    """
    if 'Finish Date' in df.columns:
        return 'Finish Date'
    elif 'Finish' in df.columns:
        return 'Finish'
    return None


def get_name_column(df):
    """
    Determine which column contains the activity name.
    
    Args:
        df: DataFrame to check
        
    Returns:
        Column name for activity name, or None if not found
    """
    if 'Activity Name (Milestone)' in df.columns:
        return 'Activity Name (Milestone)'
    elif 'Activity Name' in df.columns:
        return 'Activity Name'
    return None


def parse_dates(df, date_column):
    """
    Convert the date column to datetime format.
    
    Args:
        df: DataFrame containing the data
        date_column: Name of the date column
        
    Returns:
        DataFrame with parsed dates, or None if error
    """
    try:
        df[date_column] = pd.to_datetime(df[date_column], errors='coerce', format='mixed')
        
        # Check for any dates that failed to parse
        failed_dates = df[df[date_column].isna()]
        if len(failed_dates) > 0:
            print(f"  WARNING: {len(failed_dates)} dates failed to parse")
        
        return df
    except Exception as e:
        print(f"  ERROR: Could not parse dates: {e}")
        return None


def parse_completion_percentage(df):
    """
    Convert the Activity % Complete column to numeric values (0-1).
    
    Args:
        df: DataFrame containing the data
        
    Returns:
        DataFrame with parsed completion percentages
    """
    try:
        complete_col = df['Activity % Complete']
        
        # Convert to string, remove %, convert to float, divide by 100
        df['Activity % Complete'] = pd.to_numeric(
            complete_col.astype(str).str.rstrip('%'), 
            errors='coerce'
        ) / 100
        
        # Replace any NaN values with 0
        df['Activity % Complete'] = df['Activity % Complete'].fillna(0)
        
    except Exception as e:
        print(f"  WARNING: Could not parse completion percentages: {e}")
        df['Activity % Complete'] = 0.0
    
    return df


def extract_activity_data(df, date_column, name_column, file_idx, file_label):
    """
    Extract activity data from a DataFrame into a list of dictionaries.
    
    Args:
        df: DataFrame containing the data
        date_column: Name of the date column
        name_column: Name of the activity name column
        file_idx: Index of the file (for color assignment)
        file_label: Label for the file
        
    Returns:
        Dictionary mapping activity names to lists of entry dictionaries
    """
    activity_data = {}
    valid_count = 0
    
    for _, row in df.iterrows():
        if pd.isna(row[date_column]):
            continue
        
        activity_name = row[name_column]
        
        if activity_name not in activity_data:
            activity_data[activity_name] = []
        
        activity_data[activity_name].append({
            'file_idx': file_idx,
            'file_label': file_label,
            'date': row[date_column],
            'complete': row['Activity % Complete'],
            'activity_id': row['Activity ID']
        })
        valid_count += 1
    
    print(f"  Loaded {valid_count} valid activities")
    return activity_data


def process_status_file(status_info, file_idx):
    """
    Process a single status file and return its activity data.
    
    Args:
        status_info: Dictionary with 'file' and 'label' keys
        file_idx: Index of the file
        
    Returns:
        Dictionary of activity data, or empty dict if error
    """
    status_file = status_info['file']
    file_label = status_info['label']
    
    print(f"\nProcessing: {status_file}")
    
    # Load the CSV file
    df = load_csv_file(status_file)
    if df is None:
        return {}
    
    print(f"  Columns: {df.columns.tolist()}")
    
    # Check if it's a full schedule file
    if is_full_schedule_file(df):
        print(f"  WARNING: This appears to be a full schedule file.")
        print(f"  Please use milestone_status_report.csv files instead.")
        print(f"  Skipping this file...")
        return {}
    
    # Get column names
    date_column = get_date_column(df)
    if date_column is None:
        print(f"  ERROR: No finish date column found")
        return {}
    
    name_column = get_name_column(df)
    if name_column is None:
        print(f"  ERROR: No activity name column found")
        return {}
    
    # Parse dates and completion percentages
    df = parse_dates(df, date_column)
    if df is None:
        return {}
    
    df = parse_completion_percentage(df)
    
    # Extract activity data
    return extract_activity_data(df, date_column, name_column, file_idx, file_label)


def load_all_status_files(status_files):
    """
    Load and process all status files.
    
    Args:
        status_files: List of dictionaries with 'file' and 'label' keys
        
    Returns:
        Dictionary mapping activity names to lists of entries from all files
    """
    all_data = {}
    
    for file_idx, status_info in enumerate(status_files):
        file_data = process_status_file(status_info, file_idx)
        
        # Merge into all_data
        for activity_name, entries in file_data.items():
            if activity_name not in all_data:
                all_data[activity_name] = []
            all_data[activity_name].extend(entries)
    
    return all_data


# ============================================================
# Data Processing Functions
# ============================================================

def sort_activities_by_date(all_data):
    """
    Sort activity names by their earliest finish date.
    
    Args:
        all_data: Dictionary of activity data
        
    Returns:
        List of activity names sorted chronologically
    """
    activity_earliest_dates = {}
    for activity_name, entries in all_data.items():
        earliest_date = min(entry['date'] for entry in entries)
        activity_earliest_dates[activity_name] = earliest_date
    
    return sorted(all_data.keys(), key=lambda x: activity_earliest_dates[x])


def calculate_date_range(all_data, target_complete):
    """
    Calculate the date range for the plot (earliest - 1 month to latest + 1 month).
    
    Args:
        all_data: Dictionary of activity data
        
    Returns:
        Tuple of (min_date, max_date)
    """
    all_dates = []
    for activity in all_data.values():
        for entry in activity:
            all_dates.append(entry['date'])
    
    min_date = min(all_dates) - relativedelta(months=1)
    max_date = max(all_dates) + relativedelta(months=1)

    if(target_complete > max_date):
        max_date = target_complete + relativedelta(months=1)
    
    return min_date, max_date


# ============================================================
# Plotting Functions
# ============================================================

def plot_activities(ax, all_data, activity_names):
    """
    Plot activity markers on the axes.
    
    Args:
        ax: Matplotlib axes object
        all_data: Dictionary of activity data
        activity_names: Sorted list of activity names
    """
    for y_pos, activity_name in enumerate(activity_names):
        entries = all_data[activity_name]
        
        for entry in entries:
            file_idx = entry['file_idx']
            base_color = FILE_COLORS[file_idx % len(FILE_COLORS)]
            cmap = FILE_CMAPS[base_color]
            
            # Get marker for this file
            marker = FILE_MARKERS[file_idx % len(FILE_MARKERS)]
            
            # Get color based on completion
            color = cmap(0.25 + 0.75 * entry['complete'])
            
            # Add label only for first occurrence of each file
            label = entry['file_label'] if y_pos == 0 else ""
            
            ax.plot(entry['date'], y_pos, marker=marker, markersize=15, color=color, 
                    markeredgecolor='black', markeredgewidth=0.5,
                    label=label)


def add_target_complete_line(ax, target_complete, target_name, num_activities):
    """
    Add a vertical line marking the target completion date.
    
    Args:
        ax: Matplotlib axes object
        target_complete: Date for the vertical line
        target_name: Label for the target
        num_activities: Number of activities (for text positioning)
    """
    ax.axvline(x=target_complete, color='red', linestyle='--', 
               linewidth=2, alpha=0.7, label=target_name)
    print("target_complete check\n")
    print(f"Type: {type(target_complete)}")
    print(f"Value: {target_complete}")
    
    # Add text label offset by 0.5 months
    text_offset_date = target_complete + relativedelta(days=15)
    ax.text(text_offset_date, num_activities * 0.2, target_name, 
            rotation=90, verticalalignment='top', color='red', 
            fontsize=12, fontweight='bold')


def configure_axes(ax, activity_names, min_date, max_date, title):
    """
    Configure the axes labels, limits, and formatting.
    
    Args:
        ax: Matplotlib axes object
        activity_names: Sorted list of activity names
        min_date: Minimum date for x-axis
        max_date: Maximum date for x-axis
        title: plot title
    """
    # Set y-axis labels
    ax.set_yticks(range(len(activity_names)))
    ax.set_yticklabels(activity_names, fontsize=12)
    ax.invert_yaxis()  # Reverse order (earliest at top)
    
    # Set x-axis range
    ax.set_xlim(min_date, max_date)

    # Increase the font size of the x-axis tick labels
    ax.tick_params(axis='x', labelsize=14)
    
    # Set labels and title
    ax.set_xlabel('Finish Date', fontsize=24)
    ax.set_ylabel('Activity Name', fontsize=24)
    ax.set_title(title, fontsize=12, fontweight='bold')
    
    # Add grid
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    ax.grid(axis='y', alpha=0.3, linestyle='-')
    
    # Add legend with a title
    leg = ax.legend(loc='upper right', fontsize=16, title='Report Date', title_fontsize=16)

    # Left-justify the text inside the legend title
    leg._legend_box.align = "left"

def add_colorbars(fig, status_files):
    """
    Add colorbars for each status file's color scheme.
    
    Args:
        fig: Matplotlib figure object
        status_files: List of status file dictionaries
    """
    norm = Normalize(vmin=0, vmax=100)

    #dynamic range of color scale, account for 0% complete offset in 
    lower_bound = 0.25
    upper_bound = 1.00
    
    for idx, file_info in enumerate(status_files):
        base_color = FILE_COLORS[idx % len(FILE_COLORS)]
        full_cmap = FILE_CMAPS[base_color]
        
        # Truncate colormap colors to span exactly from 0.25 to 1.00
        color_vals = full_cmap(np.linspace(lower_bound, upper_bound, 256))
        truncated_cmap = LinearSegmentedColormap.from_list('truncated_cmap', color_vals)
        
        # Bind the truncated colormap to the 25-100 data norm
        sm = ScalarMappable(norm=norm, cmap=truncated_cmap)
        sm.set_array([])
        
        # Position colorbar
        cbar_ax = fig.add_axes([0.92 + idx * 0.03, 0.15, 0.01, 0.7])
        cbar = fig.colorbar(sm, cax=cbar_ax)
        cbar.ax.tick_params(labelsize=7)

    # label only once
    cbar.set_label('% Complete', rotation=270, labelpad=20, fontsize=10)


def create_plot(all_data, activity_names, min_date, max_date, 
                status_files, title, target_complete, target_name, output_file):
    """
    Create and save the complete plot.
    
    Args:
        all_data: Dictionary of activity data
        activity_names: Sorted list of activity names
        min_date: Minimum date for x-axis
        max_date: Maximum date for x-axis
        status_files: List of status file dictionaries
        title: Plot title
        target_complete: Date for the vertical line
        target_name: Label for the target
        output_file: Path for output image file
    """
    # Create figure and axes
    fig, ax = plt.subplots(figsize=(16, 10))
    
    # Plot the data
    plot_activities(ax, all_data, activity_names)
    
    # Add target complete line
    add_target_complete_line(ax, target_complete, target_name, 
                              len(activity_names))
    
    # Configure axes
    configure_axes(ax, activity_names, min_date, max_date, title)
    
    # Format dates on x-axis
    fig.autofmt_xdate()
    
    # Add colorbars
    add_colorbars(fig, status_files)
    
    # Adjust layout
    plt.subplots_adjust(right=0.90)
    
    # Save and show
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\nPlot saved as '{output_file}'")
    plt.show()


# ============================================================
# Main Function
# ============================================================

def process_plot(status_files     = [{'file': 'tms_det_fdr_April 2026_status.csv','label': 'Apr 26'}],
                 title            = "TMS Det. & Elec. Prototoyping",
                 target_name      = "TMS FDR complete",
                 target_complete  = datetime(2027,4,1),
                 output_file      = 'tms_det_fdr_status.png'):
    
    # Load all status files
    all_data = load_all_status_files(status_files)
    
    # Check if data was loaded
    if not all_data:
        print("\n" + "="*60)
        print("ERROR: No data loaded. Please check:")
        print("1. You are using milestone_status_report.csv files")
        print("2. NOT using 'ND Full Schedule' files")
        print("3. The files exist and are readable")
        print("="*60)
        exit(1)
    
    # Sort activities by date
    activity_names = sort_activities_by_date(all_data)
    print(f"\nTotal unique activities: {len(activity_names)}")
    
    # Calculate date range
    min_date, max_date = calculate_date_range(all_data, target_complete)
    print(f"Overall date range: {min_date.date()} to {max_date.date()}\n")
    
    # Create the plot
    create_plot(all_data, activity_names, min_date, max_date, 
                status_files, title, target_complete, target_name, output_file)

