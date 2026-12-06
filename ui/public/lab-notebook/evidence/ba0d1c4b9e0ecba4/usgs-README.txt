Files provided in this release represent unprocessed raw ascii outputs of ADCP backscatter data from the following dates.

March 21-22, 2016
	- Transects 000,003,005,006,007,008,010,011,012,013,015,019,021,023,024,025,026,027
	- GGday1_try2_0_XXX_16-03-DD_HHMMSS_ASC.TXT where XXX represents transect #s from above, DD represents day of month transect was collected, HH (MM, SS) represents 	hour (minutes, seconds) of day transect was collected
June 23, 2016
	- Set 1
		- Transects 001,002,003,004
		- GoldenGateJun_0_XXX_16-06-23_HHMMSS_ASC.TXT where XXX represents transect #s from above, HH (MM, SS) represents hour (minutes, seconds) of day transect 		was collected
	- Set 2
		- Transects 000,002,003,004,006
		- goldengatejun16day2part2_0_XXX_16-06-23_HHMMSS_ASC.TXT where XXX represents transect #s from above, HH (MM, SS) represents hour (minutes, seconds) of day 		transect was collected
February 27-28, 2017
	- Transects 000,001,002,004,008,009,010,011,012,014,017,018,019,020,024,025,026,027,028,029,030,031,032,033,034,035,036,037,038,039,040,041
	- 374906122281801_0_XXX_17-02-DD_HHMMSS_ASC.TXT where XXX represents transect #s from above, DD represents day of month transect was collected, HH (MM, SS) 	represents hour (minutes, seconds) of day transect was collected.

The following was retrieved from the Teledyne RD Instruments WinRiver II Software User's Guide dated February of 2016. 
Output format described below was pulled from the Creating an ASCII-Out Data File section beginning on page 170.
Operational documents and additional information can be downloaded from http://www.teledynemarine.com/rdi/

Classic ASCII Output Format
Each time WinRiver II opens a new ASCII-out data file, it first writes the following three lines.

ROW		FIELD	DESCRIPTION
A		1	NOTE 1 – You can enter these lines by right-clicking Transect and selecting Add Note (see Add Note).
B		1	NOTE 2 – You can enter these lines by right-clicking Transect and selecting Add Note (see Add Note).
C		1	DEPTH CELL LENGTH (cm)
		2	BLANK AFTER TRANSMIT (cm)
		3	ADCP DEPTH FROM CONFIGURATION NODE (cm)
		4	NUMBER OF DEPTH CELLS
		5	NUMBER OF PINGS PER ENSEMBLE
		6	TIME PER ENSEMBLE
		7	PROFILING MODE

Whenever WinRiver II displays a new data segment (a raw or averaged data ensemble), it writes the fol-lowing data to the ASCII-out file. The first six rows contain leader, 
scaling, navigation, and discharge in-formation. Starting with row seven, WinRiver II writes information in columns based on the bin depth. When WinRiver II writes the 
information for all bins in the current ensemble, it goes to the next ensemble and repeats the cycle starting with row one. Fields are separated by one or more spaces. 
WinRiver II does not split ensembles between files. The file size automatically increases to fit at least one ensemble. Missing data (data not sent from ADCP) are not 
included (no dashes or fill values). “Bad data” values: velocity (-32768); backscatter (255); discharge (2147483647); Latitude/Longitude (30000).

ROW		FIELD	DESCRIPTION
1		1	ENSEMBLE TIME 	-Year (at start of ensemble)
		2			- Month
		3			- Day
		4			- Hour
		5			- Minute
		6			- Second
		7			- Hundredths of seconds
		8	ENSEMBLE NUMBER (or SEGMENT NUMBER for processed or averaged raw data)
		9	NUMBER OF ENSEMBLES IN SEGMENT (if averaging ON or processing data)
		10	PITCH – Average for this ensemble (degrees)
		11	ROLL – Average for this ensemble (degrees)
		12	CORRECTED HEADING - Average ADCP heading (corrected for one cycle error) + heading offset + magnetic variation
		13	ADCP TEMPERATURE - Average for this ensemble (°C)
2		1	BOTTOM-TRACK VELOCITY 	- East(+)/West(-); average for this ensemble (cm/s or ft/s)
		2	Reference = BTM 	- North(+)/South(-)
		3				- Vertical (up[+]/down[-])
		4				- Error
2		1	BOTTOM-TRACK VELOCITY 	– GPS (GGA or VTG) Velocity (calculated from GGA String)
		Reference = GGA East(+)/West (-1)
		2	Reference = VTG - GPS (GGA or VTG) North(+)/South(-) Velocity
		3			- BT (up[+]/down[-]) Velocity
		4			- BT Error
		5	GPS/DEPTH SOUNDER 	- corrected bottom depth from depth sounder (m or ft)
						as set by user (negative value if DBT value is invalid)
		6				- GGA altitude (m or ft)
		7				- GGA ?altitude (max – min, in m or ft)
		8				- GGA HDOP x 10 + # satellites/100 (negative value if invalid for ensemble)
		9	DEPTH READING 		– Beam 1 average for this ensemble (m or ft, as set by user)
		10	(Use River Depth 	- Beam 2
		11	= Bottom Track) 	- Beam 3
		12				- Beam 4
		9	DEPTH READING 		– Depth Sounder depth
		10	(River Depth 		- Depth Sounder depth
		11	= Depth Sounder) 	- Depth Sounder depth
		12				- Depth Sounder depth
		9	DEPTH READING 		– Vertical Beam depth
		10	(River Depth 		- Vertical Beam depth
		11	= Vertical Beam) 	- Vertical Beam depth
		12				- Vertical Beam depth
3		1	TOTAL ELAPSED DISTANCE - Through this ensemble (from bottom-track or GPS data; in m or ft)
See Note	2	TOTAL ELAPSED TIME – Through this ensemble (in seconds)
		3	TOTAL DISTANCED TRAVELED NORTH (m or ft, as set by user)
		4	TOTAL DISTANCED TRAVELED EAST (m or ft, as set by user)
		5	TOTAL DISTANCE MADE GOOD – Through this ensemble (from bottom-track or GPS data in m or ft)
4		1	NAVIGATION DATA –
See Note	2			- Latitude (degrees and decimal degrees)
		3			- Longitude (degrees and decimal degrees)
		4			- GGA or VTG East velocity (in m/s or ft/s)
		5			- GGA or VTG North velocity (in m/s or ft/s)
		6			- Distance traveled in m or ft reference to GGA or VTG
5		1	DISCHARGE VALUES– Middle part of profile (measured); m3/s or ft3/s
		2	(referenced to 	- Top part of profile (estimated); m3/s or ft3/s
		3	Ref = BTM 	- Bottom part of profile (estimated); m3/s or ft3/s
		4	and Use Depth 	- Start-shore discharge estimate; m3/s or ft3/s
		5	Sounder 	- Starting distance (boat to shore); m or ft
		6	options) 	- End-shore discharge estimate; m3/s or ft3/s
		7			- Ending distance (boat to shore); m or ft
		8			- Starting depth of middle layer (or ending depth of top layer); m or ft
		9			- Ending depth of middle layer (or starting depth of bottom layer); m or ft
6		1	NUMBER OF BINS TO FOLLOW
		2	MEASUREMENT UNIT – cm or ft
		3	VELOCITY REFERENCE – BT, GGA, VTG, or NONE for current velocity data rows 7-26 fields 2-7
		4	INTENSITY UNITS - dB or counts
		5	INTENSITY SCALE FACTOR – in dB/count
		6	SOUND ABSORPTION FACTOR – in dB/m
7-26		1	DEPTH – Corresponds to depth of data for present bin (depth cell); includes ADCP depth and blanking value; in m or ft.
		2	VELOCITY MAGNITUDE
		3	VELOCITY DIRECTION
		4	EAST VELOCITY COMPONENT – East(+)/West(-)
		5	NORTH VELOCITY COMPONENT - North(+)/South(-)	
		6	VERTICAL VELOCITY COMPONENT - Up(+)/Down(-)
		7	ERROR VELOCITY
		8	BACKSCATTER 	– Beam 1
		9			- Beam 2
		10			- Beam 3
		11			- Beam 4
		12	PERCENT-GOOD
		13	DISCHARGE