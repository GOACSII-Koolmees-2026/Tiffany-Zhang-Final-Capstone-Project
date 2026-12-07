#Stage 0: Import Libraries

import math      
import random    
import csv #to read data downloaded from NASA
from bokeh.plotting import figure, output_file, show #draws plots
from bokeh.resources import INLINE  # puts Bokeh inside the .html file so the graph shows without internet
import os  # lets us print where the files were saved


#------------------------------------------------------------------------------

#config settings
data_file = "/Users/tiffanyzhang/Downloads/Research & Competitions/PSCompPars_2026.11.23_11.25.53.csv"
number_of_fake_planets = 100000 #simulated planets (Kepler and "other" planets)
starlight_noise = 30e-6 #mirrors random wobble in the star's brightness (in ONE 6-hour window)
snr_needed = 7.0 #how big a dip must be (compared to the noise) to count as detected
survey_years = 4.0 

#------------------------------------------------------------------------------

#Stage 1: Read the REAL planets
#returns four lists; periods and radii for Kepler planets, periods and radii for all others.

def read_real_planets(filename):
    #lists will fill up later
    kepler_periods = []
    kepler_radii = []
    other_periods = []
    other_radii = []

    #NASA file begins with explanation lines that start with "#"; not data, so we keep only the lines that do NOT start with "#".
    good_lines = [] #only keep lines that don't start with "#"
    file = open(filename)
    for line in file:                     
        if not line.startswith("#"):
            good_lines.append(line)        
    file.close()

    #csv.DictReader turns each line into a "row" to look up a value by column name
    rows = csv.DictReader(good_lines)
    for row in rows:
        #skip planets with missing radius/orbit
        if row["pl_orbper"] != "" and row["pl_rade"] != "":
            period = float(row["pl_orbper"])   
            radius = float(row["pl_rade"])
            #sort into Kepler or "others"
            if row["disc_facility"] == "Kepler":
                kepler_periods.append(period)
                kepler_radii.append(radius)
            else:
                other_periods.append(period)
                other_radii.append(radius)

    return kepler_periods, kepler_radii, other_periods, other_radii

#------------------------------------------------------------------------------

"""""
Stage 2: decide how the fake planets would be detected
#Input: the planet's period (days) + radius (Earth radii) ----> Output: True (detected) or False (missed)
#To qualify as seen, the planet must pass THREE tests, so failing any test means we miss the planet
"""""


def is_detected(period, radius):
    years = period/365.25 #days -> years

    """""
    TEST 1: does the orbit line up with our view????
    We only see a planet if it passes in front of its star as seen from Earth.
    Probability: (star radius) / (orbit distance)
    Context: 215.03 is how many Sun-radii fit in 1 AU
    More context: Orbit distance comes from Kepler's third law where distance = years ** (2/3)
    """""

    distance = years ** (2/3)
    chance_of_lining_up = (1/ 215.03) / distance
    if random.random() > chance_of_lining_up: #random number from 0 to 1
        return False #womp womp...it does not line up

#------------------------------------------------------------------------------
    """""
    TEST 2: did we see enough dips?
    Each time the planet passes in front of the star, the star dims slightly
    My threshold: need at least 3 dips to confirm planet detection
    """""

    transits = survey_years / years
    if transits < 3:
        return False

#------------------------------------------------------------------------------

    """""
    FINAL TEST: is the dip big enough compared to the noise?
    depth = the fraction of starlight the planet blocks
    0.0092 converts Earth radii to Sun radii
    Seeing many dips makes the signal stronger
    """""
    depth = (radius * 0.0092) ** 2
    hours = 13 * years ** (1/3) #how long one dip lasts, in hours
    noise_one_dip = starlight_noise * math.sqrt(6/hours)
    snr = depth / noise_one_dip * math.sqrt(transits)

    if snr > snr_needed:
        return True
    else:
        return False


#------------------------------------------------------------------------------

#this function shows us what fraction of planets have a period under 10 days

def share_under_10_days(periods):
    count = 0
    for p in periods:
        if p < 10:
            count = count + 1       
    return count/len(periods)     

#------------------------------------------------------------------------------

#Start a blank plot; all three plots will share this setup

#kill 4 birds with one stone; avoid repeatability
#x_axis_type="log" means each tick is 10 times bigger than the last

def new_plot(title):
    plot = figure(title=title, width=900, height=600,
                  x_axis_type="log", y_axis_type="log",
                  x_range=(0.2, 10000), y_range=(0.25, 100),
                  x_axis_label="Orbital Period (days)",
                  y_axis_label="Planet Radius (in Earth radii)")
    return plot

#------------------------------------------------------------------------------

#Plot 1 shows the real planets

def draw_real_planets(kepler_periods, kepler_radii, other_periods, other_radii):
    plot = new_plot("Real planets")
    #Each dot's position @ (period, radius)
    plot.scatter(other_periods, other_radii, size=4, color="gray", alpha=0.6,
                 legend_label="Other surveys")
    plot.scatter(kepler_periods, kepler_radii, size=4, color="orangered", alpha=0.6,
                 legend_label="Kepler")
    output_file("plot1_real_planets.html")
    show(plot)

#------------------------------------------------------------------------------

#Plot 2: a heatmap of how often fake planets are detected

"""""
Game plan:
1. Cut the plot into small boxes
2. In each box, count the fake planets and how many of them we detected
3. Draw the box darker where more are detected.
"""""

def draw_heatmap(periods, radii, detected):
    
    #these numbers were derived by taking the log 10 scale into consideration
    boxes_across = 34
    boxes_up = 17

    """""
    two grids of zeros
    total[i][j] counts every planet in box (i, j)
    found[i][j] counts only the detected ones
    """""
    total = []
    found = []
    for i in range(boxes_across): #34 boxes across
        total.append([0] * boxes_up)
        found.append([0] * boxes_up)

    #put every fake planet into its "box"
    for k in range(len(periods)):
        #log10 turns 1, 10, 100 into 0, 1, 2
        #divide by 0.1
        #drop the decimals with int() gives the box number
        i = int((math.log10(periods[k]) + 0.3) / 0.1)
        j = int((math.log10(radii[k]) + 0.3) / 0.1)
        # count it: +1 in box's total
        # +1 in found detected
        total[i][j] = total[i][j] + 1
        if detected[k]:
            found[i][j] = found[i][j] + 1

    #find the biggest detection rate
    #darkest box is the "best" one
    best_rate = 0
    for i in range(boxes_across):
        for j in range(boxes_up):
            if total[i][j] >= 20: #ignores ones with too few planets
                rate = found[i][j] / total[i][j]
                if rate > best_rate:
                    best_rate = rate

    #one rectangle per box; the darker the blue, the higher the share detected.
    plot = new_plot("Share of fake planets detected (darker blue = higher share)")
    plot.background_fill_color = "whitesmoke" #empty boxes look gray
    plot.grid.grid_line_color = None #remove grid lines

    for i in range(boxes_across):
        for j in range(boxes_up):
            if total[i][j] >= 20:
                rate = found[i][j] / total[i][j]
                strength = (rate / best_rate) ** 0.5 #square root makes faint boxes easier to see
                #box numbers -> real periods and radii for the edges
                left = 10 ** (-0.3 + 0.1 * i)
                right = 10 ** (-0.3 + 0.1 * (i + 1))
                bottom = 10 ** (-0.3 + 0.1 * j)
                top = 10 ** (-0.3 + 0.1 * (j + 1))
                plot.quad(left=left, right=right, bottom=bottom, top=top,
                          fill_color="royalblue", fill_alpha=strength,
                          line_color=None)
    output_file("plot2_detection_heatmap.html")
    show(plot)
#------------------------------------------------------------------------------

#Plot 3, fake detected planets on top of the real Kepler planets
#if simulation was perfect, the blue dots would sit RIGHT on the orange ones
#obviously, there will be some margin of error

def draw_overlay(kepler_periods, kepler_radii, fake_periods, fake_radii):
    plot = new_plot("Fake Detected Planets vs. Real Kepler Planets")
    plot.scatter(kepler_periods, kepler_radii, size=4, color="orangered", alpha=0.5,
                 legend_label="Real Kepler Planets")
    #limit to first 3000 items so the plot is not overcrowded
    plot.scatter(fake_periods[:3000], fake_radii[:3000], size=4, color="royalblue",
                 alpha=0.5, legend_label="Simulated Detections")
    output_file("plot3_overlay.html")
    show(plot)

#------------------------------------------------------------------------------

#MAIN PROGRAM: this is where everything actually runs. the heart of it all <3

random.seed(42) #fixed starting point

#Read the real planets
kepler_periods, kepler_radii, other_periods, other_radii = read_real_planets(data_file)
print("Real planets read:", len(kepler_periods) + len(other_periods))

#make fake planets, then check each one for detection
#keep three parallel lists
#item k in each list = planet k

fake_periods = []
fake_radii = []
fake_detected = []
for k in range(number_of_fake_planets):
    #Pick a random size and orbit
    period = 10 ** random.uniform(math.log10(0.5), math.log10(1000)) #in days
    radius = 10 ** random.uniform(math.log10(0.5), math.log10(20)) #in Earth radii
    fake_periods.append(period)
    fake_radii.append(radius)
    fake_detected.append(is_detected(period, radius))

#separate lists holding only the planets detected

detected_periods = []
detected_radii = []
for k in range(len(fake_periods)):
    if fake_detected[k]:
        detected_periods.append(fake_periods[k])
        detected_radii.append(fake_radii[k])

#save every fake planet to a CSV file, dedicate one line per planet
out = open("simulated_planets.csv", "w")
out.write("period_days,radius_earths,detected\n")
for k in range(len(fake_periods)):
    out.write(str(fake_periods[k]) + "," + str(fake_radii[k]) + "," + str(fake_detected[k]) + "\n")
out.close()

#compare the short-period share of planets
print("Detected", len(detected_periods), "of", number_of_fake_planets, "fake planets")
print("Share of planets with period under 10 days:")
print("All fake planets:", round(share_under_10_days(fake_periods), 3))
print("Detected fake planets:", round(share_under_10_days(detected_periods), 3))
print("Real Kepler planets:", round(share_under_10_days(kepler_periods), 3))

#finallyyyyy!!! draw the plots
draw_real_planets(kepler_periods, kepler_radii, other_periods, other_radii)
draw_heatmap(fake_periods, fake_radii, fake_detected)
draw_overlay(kepler_periods, kepler_radii, detected_periods, detected_radii)
print("The 3 plots and the CSV were saved in this folder:", os.getcwd())
print("Enjoy :)")