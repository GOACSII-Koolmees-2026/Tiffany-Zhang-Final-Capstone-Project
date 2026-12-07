I'm Tiffany, and this is my final capstone project for GOA's CS II: Analyzing Data With Python course, where I combine the concepts I've learned from this course,
from utilizing Bokeh, constructing classes, etc. I wanted to integrate these skills with another part of my identity I've been looking to expand: my interest in astrophysics.
This project uses an open-source dataset with hand picked metrics from NASA

Guiding Question for this Project: How do exoplanet catalogs favor planets with shorter orbits?
Project pipline/considerations

1. Read the real planets from the NASA file
2. Make a big list of FAKE planets with random sizes and orbits
3. For each fake planet I made a threshold to decide if a telescope like Kepler would detect it
4. Among the planets we DETECT, how many have short orbits, and then compare that to the real Kepler planets
5. Three plots so we can actually SEE the answer!

The heart of this project lives on exoplanets.py. Enjoy!