#!/usr/bin/env python
u"""
grace_months_markdown.py
Written by Tyler Sutterley (06/2020)

Creates a html markdown file with the start and end days for each dataset
Shows the range of each month for (CSR/GFZ/JPL) (RL04/RL05/RL06)
Shows which months are missing for each dataset as **missing**

Similar to ftp://podaac.jpl.nasa.gov/allData/tellus/L3/Doc/GraceMonths.html
    ftp://podaac.jpl.nasa.gov/allData/tellus/L3/Doc/gracemonths_20160112.html

INPUTS:
    Date files from read_grace.py or grace_date.py (e.g. CSR_RL05_dates.txt)

OUTPUTS:
    GRACE_months.txt
    Column 1: Month Number e.g. 004
    Column 2: Month Name e.g. Apr
    Column 3: CSR RL04 Dates
    Column 4: GFZ RL04 Dates
    Column 5: JPL RL04 Dates
    Column 6: CSR RL05 Dates
    Column 7: GFZ RL05 Dates
    Column 8: JPL RL05 Dates

COMMAND LINE OPTIONS:
    --help: list the command line options
    -R X, --release=X: GRACE data releases to run (RL04,RL05,RL06)

PYTHON DEPENDENCIES:
    numpy: Scientific Computing Tools For Python (https://numpy.org)

UPDATE HISTORY:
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
import time
import getopt
import inspect
import numpy as np
import calendar,time

#-- PURPOSE: create markdown file of GRACE/GRACE-FO "nominal" months
def grace_months(base_dir, DREL=['RL06']):

    #-- Opening output GRACE months markdown file
    filename = inspect.getframeinfo(inspect.currentframe()).filename
    filepath = os.path.dirname(os.path.abspath(filename))
    f = open(os.path.join(filepath,'GRACE-Months.md'), 'w')

    #-- Initial parameters
    #-- processing centers
    PROC = ['CSR', 'GFZ', 'JPL']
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

#-- PURPOSE: help module to describe the optional input parameters
def usage():
    print('\nHelp: {0}'.format(os.path.basename(sys.argv[0])))
    print(' -D X, --directory=X\tGRACE data directory')
    print(' -R X, --release=X\tGRACE data releases to run (RL04,RL05)\n')

#-- PURPOSE: functional call to grace_months() if running as program
def main():
    #-- Read the system arguments listed after the program
    long_options = ['help','directory=','release=']
    optlist,arglist = getopt.getopt(sys.argv[1:],'hD:R:',long_options)

    #-- command line parameters
    base_dir = os.getcwd()
    DREL = ['RL06']
    for opt, arg in optlist:
        if opt in ('-h','--help'):
            usage()
            sys.exit()
        elif opt in ("-D","--directory"):
            base_dir = os.path.expanduser(arg)
        elif opt in ("-R","--release"):
            DREL = arg.upper().split(',')
    #-- run grace months program
    grace_months(base_dir, DREL=DREL)

#-- run main program
if __name__ == '__main__':
    main()
