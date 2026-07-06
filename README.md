# dune-nd-tracking
Scripts to track DUNE ND schedule, activities, milestones

# Code:
parse.py: parse csv files outputed P6 spreadsheet to pull out activities/milestones ("milestones") by ID
          input file:
                schedule csv file dumped from P6 .xls file
                milestone csv file containing desired milestones by ID and name
          output file: "status" csv file containing activity ID, name, projected completion date, and completion percentage

        Main function:
        process_milestone_schedule(schedule_file  = input_schedule,
                                   milestone_file = input_milestones,
                                   output_file    = output_status)

plot.py:  parse "status" csv file outputed by parse.py to plot projected completion date and compleition percentage
          input: status file(s) outputed by parse.py containing milestone status information (projected compleition date, completion %)
                target name: a name for the process that is being tracked (e.g. "ND-LAr Final Design"
                target date: targeted completion date for target
          output: png file containing chart of projected milestone completion dates, with completion % shown via marker color
                        a vertical line indicates the target date and compleition

        multiple status files for the milestones can be inputted to show how these evolved with reporting date
        each status file should have a label (typically the reporting date)

        Main function:
        process_plot(status_files     = status_files,
                     target_name      = target_name,
                     target_complete  = target_complete,
                     output_file      = output_file     )


# General Procedure:
An outline of the process can be found in pareseplot.ipynb

1. Every month, reporting from the ND P6 file is uploaded here:
        https://docs.dunescience.org/cgi-bin/sso/RetrieveFile?docid=29824

2. This includes an .xls file containing the full ND schedule, which needs to be openend and converted to .csv format.
        This is the schedule csv file that goes into process_milestone_schedule

3. Prepare a milestone csv file containing the desired activities/milestones to be tracked/plotted. The format is:
        Activity ID, Activity Name

        Activity ID is the activity ID in the P6 schedule
        Activity Name is a user-assigned name for the activity that will be used as a label in the figure.
                The activity name from P6 could be used, but since these may be long or otherwise non-descriptive, this allows the
                user to manually set the name for the activity

4. Process the milestone csv file with process.py/process_milestone_schedule function to produce milestone status csv file.
        This will find the desired milestones by Activity ID in the schedule csv file and extract the projected compleition date
        and % completion

        The output format is:
                Activity ID, Activity Name (Milestone), Finish Date, Activity % Complete

        Activity ID is the activity ID in the P6 schedule
        Activity Name is the user assigned name for the activity set
        Finish Date is the projected compleition date from the P6 schedule
        Activity % Complete is the completion percentage from the P6 schedule.

5. Process the status csv file with plot.py/process_plot
        This will produce a figure showing the projected completion dates and % compleition in the status csv file.
        Multiple status_files from different reporting dates can be processed to show how these dates/compleition has changed.

   In addition to the status csv file, a "target" related to an overall goal/milestone for the activities can be specified.
   For example, if the milestones contain final design reviews for a subsystem, the target could be "Final Design Complete"
   The name and date for this target is specified indepdently from P6, though P6 information can be manually inserted.

