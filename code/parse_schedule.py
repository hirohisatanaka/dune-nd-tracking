import pandas as pd

def read_schedule_file(filename):
    """
    Read and return a schedule CSV file with stripped column names.
    
    Args:
        filename: Path to the CSV file
        
    Returns:
        pandas DataFrame with stripped column names
    """
    df = pd.read_csv(filename)
    df.columns = df.columns.str.strip()
    return df


def get_milestone_ids(milestone_df):
    """
    Extract activity IDs from milestone DataFrame.
    
    Args:
        milestone_df: DataFrame containing milestone list
        
    Returns:
        List of activity IDs
    """
    return milestone_df['Activity ID'].tolist()


def filter_matching_activities(schedule_df, milestone_ids):
    """
    Filter schedule DataFrame for activities matching milestone IDs.
    
    Args:
        schedule_df: DataFrame containing full schedule
        milestone_ids: List of activity IDs to match
        
    Returns:
        Filtered DataFrame with matching activities
    """
    return schedule_df[schedule_df['Activity ID'].isin(milestone_ids)]


def create_milestone_name_mapping(milestone_df):
    """
    Create a mapping dictionary from activity IDs to milestone names.
    
    Args:
        milestone_df: DataFrame containing milestone list
        
    Returns:
        Dictionary mapping activity IDs to milestone names
    """
    return dict(zip(milestone_df['Activity ID'], 
                   milestone_df.iloc[:, 1]))


def create_output_dataframe(matching_activities, milestone_names):
    """
    Create output DataFrame with required columns.
    
    Args:
        matching_activities: Filtered DataFrame with matching activities
        milestone_names: Dictionary mapping activity IDs to milestone names
        
    Returns:
        DataFrame with Activity ID, Activity Name, Finish Date, and % Complete
    """
    output_df = pd.DataFrame({
        'Activity ID': matching_activities['Activity ID'].values,
        'Activity Name (Milestone)': matching_activities['Activity ID'].map(milestone_names).values,
        'Finish Date': matching_activities['Finish'].values,
        'Activity % Complete': matching_activities['Activity % Complete'].values
    })
    return output_df


def save_output(output_df, output_filename):
    """
    Save output DataFrame to CSV and print results.
    
    Args:
        output_df: DataFrame to save
        output_filename: Path for output CSV file
    """
    print(output_df.to_string(index=False))
    output_df.to_csv(output_filename, index=False)
    print(f"\nResults saved to '{output_filename}'")


def process_milestone_schedule(schedule_file, milestone_file, output_file):
    """
    Main function to process milestone schedule.
    
    Args:
        schedule_file: Path to full schedule CSV
        milestone_file: Path to milestone list CSV
        output_file: Path for output CSV
    """
    # Read input files
    print(f"Reading schedule: {schedule_file}")
    print(f"Reading milestones: {milestone_file}")
    print()
    
    schedule_df = read_schedule_file(schedule_file)
    milestone_df = read_schedule_file(milestone_file)
    
    # Print column information
    print("Milestone CSV columns:", milestone_df.columns.tolist())
    print("Schedule CSV columns:", schedule_df.columns.tolist())
    print()
    
    # Get milestone IDs and filter schedule
    milestone_ids = get_milestone_ids(milestone_df)
    matching_activities = filter_matching_activities(schedule_df, milestone_ids)
    
    # Create milestone name mapping
    milestone_names = create_milestone_name_mapping(milestone_df)
    
    # Create output DataFrame
    output_df = create_output_dataframe(matching_activities, milestone_names)
    
    # Save output
    save_output(output_df, output_file)


def main(date='April 2026', system='ndlar', process='fdr'):
    """
    Main entry point for the script.
    """
    # Configuration
    date = 'April 2026'
    system = 'tms'
    process = 'det fdr'
    
    # Input filenames
    input_schedule = f"ND Full Schedule {date}.csv"
    input_milestones = f"{system}_{process}_milestone_list.csv"
    output_status = f"{system}_{process}_{date}_status.csv"
    
    # Process the milestone schedule
    process_milestone_schedule(input_schedule, input_milestones, output_status)


if __name__ == "__main__":
    main()