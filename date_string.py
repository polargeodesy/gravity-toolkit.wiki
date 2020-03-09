#!/usr/bin/env python
u"""
date_string.py
Written by Tyler Sutterley (10/2019)

Outputs strings for given dates (i.e 2002.25 = Apr 2002)
Creates a string of the date from an input decimal form date
Outputs a string for the month and the year (no days, hours, etc)

CALLING SEQUENCE:
    Format Apr02
        dstring = date_string(date)
    Format 2002_04
        dstring = date_string(date,NUM=True,REV=True,TOTYEAR=True,SEP='_')
    Format _004
        dstring = date_string(date,PREFIX='_',GRACE=True)
    Format April.2002
        dstring = date_string(date,FULL=True,TOTYEAR=True,SEP='.')

INPUTS:
    date: a single date or a range of dates in decimal format
OPTIONS:
    PREFIX: initial string before date string (i.e. '_', default: none)
    SEP: separation between month and year (i.e. '-', default: none)
    SUFFIX: string after date string (i.e. '_', default: none)
    MONTH: flag to only print the month (no year) (True/False)
    NUM: flag to print the month number instead of the name (True/False)
    TOTYEAR: flag to print the total year (2002 instead of 02)
    REV: flag to print in YEAR-MONTH order (True/False)
    FULL: flag to print the full month (April instead of Apr)
    GRACE: flag to print the GRACE month (Apr 2002 = 004)
    JULIAN: flag to print the J2000 Julian Date with 1 decimal precision

PYTHON DEPENDENCIES:
    numpy: Scientific Computing Tools For Python (http://www.numpy.org)

PROGRAM DEPENDENCIES:
    convert_julian.py: returns the calendar date and time given a Julian date

UPDATE HISTORY:
    Updated 10/2019: changing Y/N flags to True/False
    UPDATED 06/2016: using __future__ print and ASTYPE in convert_julian
    UPDATED 03/2015: added julian date option (JULIAN)
        using convert_julian for calculating the calendar month
    UPDATED 10/2014: using range of days each month to determine
        the month for each date
    UPDATED 02/2014: minor code updates with if statements
    UPDATED 08/2013: changed options to (Y/N), merged full and shortened
        months, (will truncate full name in not full-case)
        added PREFIX, SUFFIX and GRACE flags
        edited program to be simpler (
        changed name to date_string.py
    UPDATED 06/11/2013: added FULL option to output the full month name
    UPDATED 06/2013: converted to python
    UPDATED 09/2012: added options (original was form Apr02 only)
    Written 07/2012: date_str.pro
"""
from __future__ import print_function

import numpy as np
from convert_julian import convert_julian

def date_string(date_input, PREFIX='', SEP='', SUFFIX='', MONTH=False,
    NUM=False, TOTYEAR=False, REV=False, FULL=False, GRACE=False, JULIAN=False):

    #-- convert single value into list object
    if (np.ndim(date_input) == 0):
        date_input = [date_input]

    #-- string for each month
    months_full = ['January', 'February', 'March', 'April', 'May', 'June', \
        'July', 'August', 'September', 'October', 'November', 'December']
    #-- list object for output string
    out_string = []

    #-- for each date
    for date in date_input:
        #-- calendar year of date
        year = np.floor(date)
        #-- check if year is a leap year
        if ((year % 4) == 0):
            #-- Leap Year
            dpy = 366
        else:
            #-- Standard Year
            dpy = 365
        #-- calculate the day of the year
        DofY = (date % 1)*dpy
        #-- calculate the Julian date of the input date from year and DofY
        JD = np.float(367.0*year - \
            np.floor(7.0*(year + np.floor(10.0/12.0))/4.0) - \
            np.floor(3.0*(np.floor((year - 8.0/7.0)/100.0) + 1.0)/4.0) +\
            np.floor(275.0/9.0) + DofY + 1721028.5)
        #-- convert to calendar date
        cal_date = convert_julian(JD, ASTYPE=np.int)

        #-- set the month string for the various cases
        if NUM:
            #-- NUM: print the month number (default is month name)
            month_str = '{0:02d}'.format(cal_date['month'])
        elif GRACE:
            #-- GRACE: print the GRACE month (Apr 02 = 004)
            month_str = '{0:03d}'.format(np.int(12.0*(year-2002.0) +
                cal_date['month']))
        elif JULIAN:
            #-- JULIAN: print the Julian Date (J2000 standard epoch)
            month_str = '{0:0.1f}'.format(JD - 2451545.0)
        elif FULL:
            #-- FULL: print the full month string
            #-- Full name of each month (month-1 to convert to indice)
            month_m1 = cal_date['month']-1
            month_str = months_full[month_m1]
        else:
            #-- default: print the first 3 characters of the month string
            #-- name of each month (month-1 to convert to indice)
            month_m1 = cal_date['month']-1
            month_str = months_full[month_m1][:3]

        #-- set the year string (if applicable)
        if (MONTH or GRACE or JULIAN):
            #-- MONTH is a flag to only print the month (no years)
            #-- GRACE date and JULIAN date also will have no year strings
            year_str = ''
        else:#-- else: print the year as well
            year_str = '{0:0.0f}'.format(year)
            #-- TOTYEAR is a flag to print the entire year (i.e 2002)
            #-- default is the last 2 digits
            if not TOTYEAR:
                year_str = year_str[2:]

        #-- REV: print YEAR then MONTH
        #-- PREFIX: initial string listed as option
        #-- SEP: separation between MONTH and YEAR (or vice-versa)
        #-- SUFFIX: post string listed as option
        if REV:
            out_string.append(PREFIX + year_str + SEP + month_str + SUFFIX)
        else:
            out_string.append(PREFIX + month_str + SEP + year_str + SUFFIX)
    #-- return the output string
    return out_string
