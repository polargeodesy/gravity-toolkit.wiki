#!/usr/bin/env python
u"""
grace_months_markdown.py
Written by Tyler Sutterley (01/2021)

Creates a html markdown file with the start and end days for each dataset
Shows the range of each month for (CSR/GFZ/JPL) (RL04/RL05/RL06)
Shows which months are missing for each dataset as **missing**

INPUTS:
    base_dir: Working data directory for GRACE/GRACE-FO data

OPTIONS:
    DREL: GRACE/GRACE-FO data release (RL04, RL05, RL06)

OUTPUTS:
    GRACE-Months.md
    Column 1: GRACE Month
    Column 2: Calendar Month and Year
    Column 3: CSR RL06 Dates
    Column 4: GFZ RL06 Dates
    Column 5: GSFC v02.4 Mascon Dates
    Column 6: JPL RL06 Dates

COMMAND LINE OPTIONS:
    --help: list the command line options
    -D X, --directory X: Working data directory
    -R X, --release X: GRACE data releases to run (RL06,v02.4)

PYTHON DEPENDENCIES:
    numpy: Scientific Computing Tools For Python (https://numpy.org)

UPDATE HISTORY:
    Updated 01/2021: use argparse to set parameters
        add column for GSFC v02.4 GRACE mascons
    Updated 06/2020: use full calendar years to not require local dependencies
    Updated 03/2020: local import of required dependencies
    Updated 05/2018: added options for release 6
    Updated 05-06/2016: using __future__ print function. format month lines
    Updated 03/2016: using getopt to set RL04 parameter, added new help module
        forked for markdown table creation
    Updated 10/2015: cleaned up and added a few comments
    Updated 11/2014: minor updates to code. added main definition
    Updated 10/2014: updated comments, current Sean Geocenter file
    Updated 05/2014: added OPTION to not run RL04
    Updated 07/2013: minor update: new Sean geocenter file
        moved geocenter files to grace.dir/geocenter.dir/
    Updated 05/2013: converted to Python and added years to month label
    Updated 03/2013: changed degree 1 to show both RL04 and RL05
    Updated 02/2013: new degree 1 file from Sean Swenson
        Changed to read from ascii files created from grace_date.pro
    Updated 11/2012: added DEG1 and SLR outputs
    Written 07/2012
"""
from __future__ import print_function

import sys
import os
import inspect
import argparse
import numpy as np
import calendar,time

#-- PURPOSE: create markdown file of GRACE/GRACE-FO "nominal" months
def grace_months(base_dir, DREL=['RL06','v02.4']):

    #-- Opening output GRACE months markdown file
    filename = inspect.getframeinfo(inspect.currentframe()).filename
    filepath = os.path.dirname(os.path.abspath(filename))
    f = open(os.path.join(filepath,'GRACE-Months.md'), 'w')

    #-- Initial parameters
    #-- processing centers
    PROC = ['CSR', 'GFZ', 'GSFC','JPL']
    #-- read from GSM datasets
    DSET = 'GSM'
    #-- maximum month of the datasets
    #-- checks for the maximum month between processing centers
    max_mon = 0
    #-- contain the information for each dataset
    var_info = {}

    #-- Looping through data releases first (all RL04 then all RL05)
    #-- for each considered data release (RL04,RL05)
    for rl in DREL:
        #-- for each processing centers (CSR, GFZ, JPL)
        for pr in PROC:
            #-- Setting the data directory for processing center and release
            grace_dir = os.path.join(base_dir,pr,rl,DSET)
            #-- read GRACE date ascii file
            #-- file created in read_grace.py or grace_dates.py
            grace_date_file = '{0}_{1}_DATES.txt'.format(pr,rl)
            if os.access(os.path.join(grace_dir,grace_date_file), os.F_OK):
                #-- skip the header line
                date_input = np.loadtxt(os.path.join(grace_dir,grace_date_file),
                    skiprows=1)
                #-- number of months
                nmon = np.shape(date_input)[0]

                #-- Setting the dictionary key e.g. 'CSR RL04'
                var_name = '{0} {1}'.format(pr,rl)

                #-- Creating a python dictionary for each dataset with parameters:
                #-- month #, start year, start day, end year, end day
                #-- Purpose is to get all of the dates loaded for each dataset
                #-- Adding data to dictionary for data processing and release
                var_info[var_name] = {}
                #-- allocate for output variables
                var_info[var_name]['mon'] = np.zeros((nmon),dtype=np.int)
                var_info[var_name]['styr'] = np.zeros((nmon),dtype=np.int)
                var_info[var_name]['stday'] = np.zeros((nmon),dtype=np.int)
                var_info[var_name]['endyr'] = np.zeros((nmon),dtype=np.int)
                var_info[var_name]['endday'] = np.zeros((nmon),dtype=np.int)
                #-- place output variables in dictionary
                for i,key in enumerate(['mon','styr','stday','endyr','endday']):
                    #-- first column is date in decimal form (start at 1 not 0)
                    var_info[var_name][key] = date_input[:,i+1].astype(np.int)
                #-- Finding the maximum month measured
                if (var_info[var_name]['mon'].max() > max_mon):
                    #-- if the maximum month in this dataset is greater
                    #-- than the previously read datasets
                    max_mon = np.int(var_info[var_name]['mon'].max())

    #-- sort datasets alphanumerically
    var_name = sorted(var_info.keys())
    #-- printing header and markdown table format lines to file
    header = '{0}|{1}|{2}'.format('Month', 'Date', '|'.join(var_name))
    print(header, file=f)
    print('|'.join(':'+'-'*(len(s)-2)+':' for s in header.split('|')), file=f)
    #-- format for each valid month
    month_format = '{0:4d}_{1:03d}&ndash;{2:4d}_{3:03d}'

    #-- for each possible month
    #-- GRACE starts at month 004 (April 2002)
    #-- max_mon+1 to include max_mon
    for m in range(4, max_mon+1):
        #-- finding the month name e.g. Apr
        calendar_year = 2002 + (m-1)//12
        calendar_month = (m-1) % 12 + 1
        month_string = calendar.month_abbr[calendar_month]
        #-- create list object for output string
        output_string = []
        #-- for each processing center and data release
        for var in var_name:
            #-- find if the month of data exists
            #-- exists will be greater than 0 if there is a match
            exists = np.count_nonzero(var_info[var]['mon'] == m)
            if (exists != 0):
                #-- if there is a matching month
                #-- indice of matching month
                ind, = np.nonzero(var_info[var]['mon'] == m)
                #-- start date
                SY, = var_info[var]['styr'][ind]
                SD, = var_info[var]['stday'][ind]
                #-- end date
                EY, = var_info[var]['endyr'][ind]
                ED, = var_info[var]['endday'][ind]
                #-- output string is the date range
                #-- string format: 2002_102--2002_120
                output_string.append(month_format.format(SY,SD,EY,ED))
            else:
                #-- if there is no matching month = missing
                output_string.append('**missing**')

        #-- create single string with output string components
        #-- formatting the strings to be 20 characters in length
        args = (m,month_string,calendar_year,'|'.join(output_string))
        #-- printing data line to file
        print('{0:03d}|{1}{2}|{3}'.format(*args), file=f)

    #-- print footer text
    a=(time.strftime('%Y-%m-%d',time.localtime()),os.path.basename(sys.argv[0]))
    print('\nTable created on {0} with [`{1}`](./data/{1})\n'.format(*a),file=f)

    #-- close months file
    f.close()

#-- PURPOSE: program that calls grace_months() with set parameters
def main():
    #-- command line parameters
    #-- Read the system arguments listed after the program
    parser = argparse.ArgumentParser(
        description="""Creates a html markdown file with the start
            and end days for each dataset
            """
    )
    #-- command line parameters
    #-- working data directory
    parser.add_argument('--directory','-D',
        type=lambda p: os.path.abspath(os.path.expanduser(p)),
        default=os.getcwd(),
        help='Working data directory')
    #-- GRACE/GRACE-FO data release
    parser.add_argument('--release','-r',
        metavar='DREL', type=str, nargs='+',
        default=['RL06','v02.4'],
        help='GRACE/GRACE-FO Data Release')
    args = parser.parse_args()

    #-- run grace months program
    grace_months(args.directory, DREL=args.release)

#-- run main program
if __name__ == '__main__':
    main()
