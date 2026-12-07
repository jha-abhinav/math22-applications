"""Source cards: every published value used anywhere in the collection.

Each card was opened and read on December 6, 2026 (or the date in its note).
`rows` hold the exact published values used, as written by the source (units included).
Secondary sources are labeled as secondary in their notes.
"""

ACCESSED = "2026-12-06"

S = {}

def card(key, title, url, kind, note, rows, headers=("Quantity", "Published value")):
    S[key] = {"title": title, "url": url, "kind": kind, "note": note,
              "headers": list(headers), "rows": [list(r) for r in rows]}

# ---------------------------------------------------------------- Week 2
card("stoos_st", "Stoosbahn, the steepest funicular railway in the world (Switzerland Tourism)",
     "https://www.myswitzerland.com/en-th/experiences/stoosbahnthe-steepest-funicular-railway-in-the-world/",
     "Published operator and tourism figures",
     "Switzerland Tourism, the national tourism organization, accessed December 6, 2026. The page also says the "
     "spherical cabins adapt to the gradient so that passengers stay upright. Figures are rounded.",
     [("Gradient (maximum)", "110% (47.73 degrees)"), ("Altitude difference", "744 metres"),
      ("Length", "1,740 metres"), ("Duration", "between 4 and 7 minutes")])
card("stoos_lu", "Standseilbahn Schwyz–Stoos (Lucerne Tourism)",
     "https://www.luzern.com/en/poi/standseilbahn-schwyz-stoos",
     "Published operator figures (regional tourism office)",
     "Lucerne Tourism page compiled by Stoos-Muotatal Tourismus, accessed December 6, 2026. The same page gives the "
     "maximum gradient as both 47 and 47.7 degrees; 110% corresponds to arctan(1.1) = 47.73 degrees.",
     [("Altitude climbed, Schwyz to Stoos", "744 metres"), ("Valley station to mountain station", "1740 metres"),
      ("People per cabin", "34"), ("Cabins per carriage", "4"), ("Capacity per trip", "136 people")])
card("noaa_sc", "NOAA station 9413745, Santa Cruz, Monterey Bay: location",
     "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/9413745.json",
     "Published station coordinates",
     "NOAA Center for Operational Oceanographic Products and Services station metadata, accessed December 6, 2026. "
     "Used only for the latitude of Santa Cruz.",
     [("Station", "Santa Cruz, Monterey Bay (9413745)"), ("Latitude", "36.9583° N"), ("Longitude", "122.017° W")])
card("nasa_earth", "NASA Earth Fact Sheet",
     "https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html",
     "Published planetary parameters",
     "NASA Space Science Data Coordinated Archive, page last updated November 15, 2024, accessed December 6, 2026. "
     "The surface density, scale height, and mass of the atmosphere are global representative values.",
     [("Equatorial radius", "6378.137 km"), ("Polar radius", "6356.752 km"), ("Volumetric mean radius", "6371.000 km"),
      ("Obliquity to orbit", "23.44°"), ("Surface gravity (mean)", "9.820 m/s²"),
      ("Total mass of atmosphere", "5.1 × 10¹⁸ kg"), ("Surface density", "1.217 kg/m³"), ("Scale height", "8.5 km"),
      ("Surface pressure", "1014 mb")])
card("astm_e1036", "ASTM E1036-12, Table 1: reporting conditions for photovoltaic modules",
     "https://store.astm.org/e1036-12.html",
     "Published standard (table shown on the standard's public page)",
     "ASTM International, Standard Test Methods for Electrical Performance of Nonconcentrator Terrestrial "
     "Photovoltaic Modules and Arrays Using Reference Cells. The standard reporting irradiance is a laboratory "
     "reference value, not a forecast for Santa Cruz; the problem uses it as the strength of the direct beam.",
     [("Standard reporting conditions: total irradiance", "1000 W m⁻²"), ("Device temperature", "25 °C")])
card("esa_iss", "ESA: ISS, the International Space Station",
     "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/International_Space_Station/ISS_International_Space_Station",
     "Published mission parameters",
     "European Space Agency fact page, accessed December 6, 2026. The altitude varies with drag and reboosts.",
     [("Orbital altitude", "370–460 km"), ("Orbital inclination", "51.6°"),
      ("Orbital velocity", "7.6–7.7 km/s (around 27 500 km/h)")])
card("nasa_soyuz", "NASA Space Station blog: Soyuz Spacecraft Launches New Crew for Station Arrival Today (July 14, 2026)",
     "https://www.nasa.gov/blogs/spacestation/2026/07/14/soyuz-spacecraft-launches-new-crew-for-station-arrival-today/",
     "Official mission report",
     "NASA, accessed December 6, 2026.",
     [("Launch", "Soyuz MS-29 from the Baikonur Cosmodrome in Kazakhstan, 10:47 a.m. EDT"),
      ("Crew", "NASA astronaut Anil Menon and Roscosmos cosmonauts Pyotr Dubrov and Anna Kikina"),
      ("Trip", "a two-orbit, three-hour trip to the orbital complex")])
card("esa_baikonur", "ESA: Baikonur Cosmodrome",
     "https://esa.int/Science_Exploration/Space_Science/Baikonur_Cosmodrome",
     "Published site location",
     "European Space Agency, accessed December 6, 2026. The coordinates are rounded to 0.1°.",
     [("Location", "45.6° N, 63.4° E")])

# ---------------------------------------------------------------- Week 3
card("cdc_bmi", "CDC: Adult BMI categories",
     "https://www.cdc.gov/bmi/adult-calculator/bmi-categories.html",
     "Official classification",
     "U.S. Centers for Disease Control and Prevention, accessed December 6, 2026. Categories apply to adults 20 and "
     "older. BMI is weight in kilograms divided by the square of height in meters.",
     [("Underweight", "Less than 18.5 kg/m²"), ("Healthy weight", "18.5 to less than 25"),
      ("Overweight", "25 to less than 30"), ("Obesity", "30 or greater")])
card("unesco_fuji", "UNESCO World Heritage: Fujisan, sacred place and source of artistic inspiration",
     "https://whc.unesco.org/en/list/1418/",
     "Official description",
     "UNESCO World Heritage Centre listing, accessed December 6, 2026.",
     [("Height", "3,776 meters"), ("Description", "a solitary strato-volcano, around 100 km south-west of Tokyo"),
      ("Form", "almost perfect, snow-capped conical form")])
card("fuji_trails", "Official Website for Mt. Fuji Climbing: comparison of routes",
     "https://www.fujisan-climb.jp/en/comparison-of-routes/",
     "Published trail data (official climbing website)",
     "Accessed December 6, 2026. Trail lengths are walking distances along the trails, not horizontal distances. "
     "Another page of the same site lists the Fujinomiya and Subashiri trailheads at 2,380 m and 1,970 m; this "
     "card uses the comparison page.",
     [("Yoshida trailhead (Fuji-Subaru Line 5th station)", "2,305 m; ascent 6.8 km"),
      ("Fujinomiya trailhead (5th station)", "2,400 m; ascent 4.3 km"),
      ("Gotemba trailhead (New 5th station)", "1,440 m; ascent 10.5 km"),
      ("Subashiri trailhead (5th station)", "2,000 m; ascent 6.9 km")],
     headers=("Trailhead", "Elevation; ascent distance"))
card("usgs_ndvi", "USGS: Landsat Normalized Difference Vegetation Index",
     "https://www.usgs.gov/landsat-missions/landsat-normalized-difference-vegetation-index",
     "Official product description",
     "U.S. Geological Survey, accessed December 6, 2026.",
     [("Definition", "NDVI = (NIR − R) / (NIR + R)"), ("Landsat 8–9", "NDVI = (Band 5 − Band 4) / (Band 5 + Band 4)")])
card("nasa_ndvi", "NASA Earth Observatory: Measuring Vegetation (NDVI)",
     "https://earthobservatory.nasa.gov/features/MeasuringVegetation/measuring_vegetation_2.php",
     "Explanatory article (NASA)",
     "NASA Earth Observatory, accessed December 6, 2026. The page describes how chlorophyll absorbs visible light "
     "(0.4–0.7 µm) and leaf structure reflects near-infrared light (0.7–1.1 µm).",
     [("Range of NDVI", "from −1 to +1"), ("Densest green leaves", "close to +1 (0.8–0.9)")])
card("unesco_okavango", "UNESCO World Heritage: Okavango Delta",
     "https://whc.unesco.org/en/list/1432/",
     "Official description",
     "UNESCO World Heritage Centre listing, accessed December 6, 2026.",
     [("Type", "large low-gradient alluvial fan or ‘Inland Delta’ in north-western Botswana, without an outlet to the sea"),
      ("Permanent swamps", "approximately 600,000 ha"), ("Seasonally flooded grassland", "up to 1.2 million ha")])

# ---------------------------------------------------------------- Week 4
card("wct_nelson", "Nelson et al., Review of the federal interagency process used to select the new Wind Chill Temperature (WCT) index",
     "https://studio.m-anage.com/ams/pdfpapers/26911.pdf",
     "Conference paper by the agencies that adopted the index (American Meteorological Society)",
     "C. A. Nelson, M. Tew, G. Phetteplace, R. Schwerdt, A. Maarouf, R. Osczevski, M. Bluestein, J. Shaykewich, "
     "and others (OFCM, NWS, Meteorological Service of Canada, and partners), AMS paper P1.9 describing the 2001 "
     "index. The paper notes that wind chill does not apply to inanimate objects.",
     [("Metric formula", "WCT = 13.12 + 0.6215T − 11.37V^0.16 + 0.3965TV^0.16"),
      ("T", "air temperature in °C"), ("V", "observed wind speed at 10 m elevation in km/hr")])
card("eccc_wc", "Environment and Climate Change Canada: Wind chill and the Wind Chill Index",
     "https://www.canada.ca/en/services/environment/weather/severeweather/wind-chill-index.html",
     "Official chart and risk categories",
     "Government of Canada, accessed December 6, 2026. Chart values in °C, rounded to whole degrees; rows are wind "
     "speed (km/h), columns air temperature (°C). Only the −20 °C column and the risk thresholds are used.",
     [("Wind 10 km/h, air −20 °C", "−27"), ("Wind 20 km/h, air −20 °C", "−30"), ("Wind 30 km/h, air −20 °C", "−33"),
      ("Wind 40 km/h, air −20 °C", "−34"), ("Wind 50 km/h, air −20 °C", "−35"),
      ("High risk", "−28 to −39: exposed skin can freeze in 10 to 30 minutes")],
     headers=("Chart entry", "Wind chill"))
card("npl_mackenzie", "NPL: Technical Guides – Speed of Sound in Sea-Water (Mackenzie equation)",
     "https://resource.npl.co.uk/acoustics/techguides/soundseawater/underlying-phys.html",
     "Published empirical equation (national measurement institute)",
     "UK National Physical Laboratory, accessed December 6, 2026, quoting K. V. Mackenzie (1981), J. Acoust. Soc. Am. "
     "70, 807–812. T in °C, S in parts per thousand, D in meters.",
     [("c(D,S,T)", "1448.96 + 4.591T − 5.304×10⁻²T² + 2.374×10⁻⁴T³ + 1.340(S−35) + 1.630×10⁻²D + 1.675×10⁻⁷D² − 1.025×10⁻²T(S−35) − 7.139×10⁻¹³TD³"),
      ("Range of validity", "temperature 2 to 30 °C, salinity 25 to 40 ppt, depth 0 to 8000 m")])
card("purdue_vdw", "Purdue University: Deviations from the Ideal Gas Law (van der Waals constants)",
     "https://chemed.chem.purdue.edu/genchem/topicreview/bp/ch4/deviation.php",
     "Teaching table (university chemistry department)",
     "Purdue University Department of Chemistry general chemistry review, accessed December 6, 2026. Secondary "
     "compilation; the same b and the equivalent a = 3.640 L²·bar/mol² appear in the CRC Handbook.",
     [("CO₂: a", "3.592 L²·atm/mol²"), ("CO₂: b", "0.04267 L/mol")])
card("nist_co2", "NIST Chemistry WebBook: carbon dioxide, phase-change data",
     "https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Mask=4",
     "Evaluated measurement compilation",
     "NIST Standard Reference Database 69, accessed December 6, 2026. Several measurements are listed; three are "
     "shown with their references.",
     [("Critical temperature", "304.18 ± 0.04 K (Suehiro et al., 1996); 304.200 ± 0.02 K (Morrison, 1981)"),
      ("Critical pressure", "73.825 ± 0.005 bar (Angus et al., 1976)"), ("Critical volume", "0.0919 ± 0.001 L/mol (Li and Kiran, 1988)")])
card("nist_r", "NIST: 2022 CODATA recommended values (wallet card)",
     "https://pml.nist.gov/cuu/pdf/wallet_2022.pdf",
     "Fundamental constant",
     "NIST SP 959 (May 2024). R is exact in the SI. With 1 atm = 101 325 Pa (exact), R = 0.0820574 L·atm/(mol·K).",
     [("Molar gas constant R", "8.314 462 618… J mol⁻¹ K⁻¹")])
card("mpg_decaf", "Max Planck Society: Coffee withdrawal (Kurt Zosel and supercritical CO₂)",
     "https://www.mpg.de/8365156/coffee-decaffeination-processes",
     "Institutional history article",
     "Max-Planck-Gesellschaft, accessed December 6, 2026. The article’s 30.1 °C for the critical temperature differs "
     "from NIST’s 304.18 K = 31.03 °C; the problem uses NIST.",
     [("Supercritical CO₂ (article)", "above 30.1 °C and 73.8 bar"), ("Decaffeination vessel", "70 °C and 162 bar"),
      ("Discovery", "1967: caffeine dissolves in supercritical CO₂; patent three years later")])
card("kofo_scco2", "Max-Planck-Institut für Kohlenforschung: Supercritical Carbon Dioxide",
     "https://www.kofo.mpg.de/en/research/services/technical-laboratories/research-topics/supercritical-carbon-dioxide",
     "Institute research page",
     "Accessed December 6, 2026.",
     [("Origin", "developed at the institute (Mülheim an der Ruhr) by Dr. Kurt Zosel in the 1960s"),
      ("Scale", "more than 100,000 tons of decaffeinated coffee per year, worldwide")])

# ---------------------------------------------------------------- Week 5
card("nps_sherman", "National Park Service: The General Sherman Tree",
     "https://www.nps.gov/seki/learn/nature/sherman.htm",
     "Published measurements",
     "Sequoia and Kings Canyon National Parks, accessed December 6, 2026. The page also says an average mature giant "
     "sequoia adds enough wood each year to make a sixty-foot-tall, three-foot-diameter oak tree.",
     [("Height above base", "274.9 ft (83.8 m)"), ("Maximum diameter at base", "36.5 ft (11.1 m)"),
      ("Diameter 60 ft (18.3 m) above base", "17.5 ft (5.3 m)"), ("Volume of trunk", "52,500 cubic ft (1,486.6 cubic meters)")])
card("brit_foucault", "Encyclopaedia Britannica: Foucault pendulum",
     "https://britannica.com/science/Foucault-pendulum",
     "Encyclopedia (secondary)",
     "Accessed December 6, 2026. Describes Foucault’s 1851 pendulum in the Panthéon, Paris.",
     [("Bob", "28-kg (62-pound) iron ball"), ("Wire", "steel wire 67 metres (220 feet)")])
card("lemonde_foucault", "Le Monde with AFP: Le pendule de Foucault retourne au Panthéon (2015)",
     "https://people.mio.osupytheas.fr/~petrenko/TEACHING/OPB305/Mini_biblio_and_or_Fun/Foucault.pdf",
     "News report (copy hosted by a university teaching page)",
     "Le Monde.fr with AFP, September 15, 2015. ‘des allers et retours toutes les 16,5 secondes pendant six heures’: "
     "a full back-and-forth every 16.5 s, for six hours.",
     [("Period (back and forth)", "16.5 s"), ("Bob", "28 kg")])
card("nws_radiosonde", "NOAA National Weather Service: Radiosonde Observation fact sheet",
     "https://www.weather.gov/upperair/factsheet",
     "Official program description",
     "Accessed December 6, 2026.",
     [("Ascent rate", "about 300 meters/minute (about 1,000 feet/minute)"),
      ("Balloon diameter at release", "about 1.5 meters (about 5 feet)"),
      ("Balloon diameter at burst", "6 to 8 meters (20 to 25 feet)"),
      ("Altitude reached", "can exceed 35 km (about 115,000 feet)")])
card("nasa_atmos", "NASA Glenn Research Center: Earth Atmosphere Model (metric units)",
     "https://www.grc.nasa.gov/www/k-12/airplane/atmosmet.html",
     "Published curve fit for teaching",
     "Accessed December 6, 2026. Fits to standard-atmosphere data; T in °C, p in kPa, h in meters.",
     [("Troposphere (h below 11,000 m): temperature", "T = 15.04 − .00649 h"),
      ("Troposphere: pressure", "p = 101.29 [(T + 273.1)/288.08]^5.256")])

# ---------------------------------------------------------------- Week 6
card("doc_taranaki", "NZ Department of Conservation: Taranaki Maunga summit climb (brochure)",
     "https://dxcprod.doc.govt.nz/globalassets/documents/parks-and-recreation/tracks-and-walks/taranaki/taranaki-maunga-summit-climb-brochure.pdf",
     "Official track information",
     "Te Papa Atawhai / Department of Conservation, accessed December 6, 2026. Distances are along the track.",
     [("Summit", "2518 m"), ("North Egmont", "946 m"), ("Tahurangi Lodge", "1492 m"), ("The Lizard", "2134 m"),
      ("Tahurangi Lodge to Summit", "3–4 hr, 2.3 km")])
card("doc_reserve", "NZ Department of Conservation: Te Papa-Kura-o-Taranaki (Egmont National Park), history",
     "https://www.doc.govt.nz/parks-and-recreation/places-to-go/taranaki/places/egmont-national-park/?tab-id=50583",
     "Official park history",
     "Accessed December 6, 2026.",
     [("1881 forest reserve", "slopes within a 9.6 kilometre radius of the summit")])
card("wmo_records", "WMO: Records of Weather and Climate Extremes (as of 31 July 2025)",
     "https://public.wmo.int/sites/default/files/2025-07/Table_Records_25Jul2025.pdf",
     "Official record table",
     "World Meteorological Organization archive table, accessed December 6, 2026.",
     [("Lowest sea-level air pressure (excluding tornadoes)", "870 hPa, 12 October 1979"),
      ("Site", "Eye of Typhoon Tip, 16°44′N, 137°46′E, 0 m")])
card("bionum_ecoli", "BioNumbers 108082: E. coli swimming speed (from Maeda et al., 1976)",
     "https://bionumbers.hms.harvard.edu/bionumber.aspx?id=108082",
     "Curated database entry quoting a peer-reviewed paper",
     "Harvard BioNumbers, accessed December 6, 2026. Reference: K. Maeda, Y. Imae, J.-I. Shioi, F. Oosawa, "
     "Effect of temperature on motility and chemotaxis of Escherichia coli, J. Bacteriol. 127(3), 1039–1046 (1976).",
     [("Swimming speed", "~30 μm/sec"),
      ("Temperature change felt in the paper’s gradient", "at most 0.06 °C/s around 30 °C")])

# ---------------------------------------------------------------- Week 7
card("noaa_co2gl", "NOAA Global Monitoring Laboratory: global annual mean CO₂",
     "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_gl.txt",
     "Published measurement series",
     "Dry-air mole fraction from NOAA’s global cooperative air-sampling network; the file header asks users to cite "
     "GML. Accessed December 6, 2026; the most recent year in the file may be revised.",
     [("2000", "368.96"), ("2005", "378.98"), ("2010", "388.76"), ("2015", "399.65"), ("2020", "412.44"), ("2023", "419.31")],
     headers=("Year", "Global mean CO₂ (ppm)"))
card("usgs_kea", "USGS Hawaiian Volcano Observatory: Mauna Kea",
     "https://www.usgs.gov/volcanoes/mauna-kea",
     "Official volcano facts",
     "Accessed December 6, 2026. The same page calls Mauna Kea ‘a scant 35 m (115 ft) higher than nearby Mauna Loa’; "
     "its listed summit elevations differ by 38 m.",
     [("Summit elevation", "4,207 m (13,803 ft)")])
card("usgs_loa", "USGS Hawaiian Volcano Observatory: Mauna Loa",
     "https://www.usgs.gov/volcanoes/mauna-loa",
     "Official volcano facts", "Accessed December 6, 2026.",
     [("Summit elevation", "4,169 m (13,679 ft)")])
card("wiki_saddle", "Wikipedia: Hawaii Route 200 (Saddle Road)",
     "https://en.wikipedia.org/wiki/Hawaii_Route_200",
     "Encyclopedia (secondary)",
     "Secondary source, accessed December 6, 2026. The crest is near Puʻu Huluhulu at mile 28, where the Mauna Kea "
     "Summit Road and the Mauna Loa Observatory Road meet the highway.",
     [("Maximum elevation of the highway", "6,632 feet (2,021 m)")])
card("brit_aqueduct", "Encyclopaedia Britannica: California Aqueduct",
     "https://www.britannica.com/topic/California-Aqueduct",
     "Encyclopedia (secondary)",
     "Accessed December 6, 2026. Channel sizes vary along the aqueduct; this is the typical section.",
     [("Typical section", "concrete-lined canal 12 metres (40 feet) wide at the base"),
      ("Average depth of flow", "9 metres (30 feet)"), ("Length", "about 1,135 km (705 miles)")])
card("usbr_slopes", "U.S. Bureau of Reclamation: Water Operation and Maintenance Bulletin No. 147 (1989)",
     "https://www.usbr.gov/tsc/techreferences/hydraulics_lab/pubs/PAP/PAP-0549.pdf",
     "Government engineering bulletin",
     "Article ‘A Sound Marriage: Sidewalk Blocks and Polyethylene Combine to Form a Unique Canal Liner’, reprinted "
     "in the bulletin. Side slopes are horizontal:vertical. Guidance for one kind of lining, used here only as a "
     "typical stability limit.",
     [("Simple farm delivery ditches", "a 1-1/2:1 sideslope is probably adequate"),
      ("Larger ditch sections", "a 2:1 sideslope would be more stable")])

# ---------------------------------------------------------------- Week 8
card("usps_size", "USPS: Parcel size, weight, and fee standards",
     "https://faq.usps.com/articles/Knowledge/Parcel-Size-Weight-Fee-Standards",
     "Official mailing rules",
     "United States Postal Service, accessed December 6, 2026. Length is the longest dimension; girth is the "
     "distance around the thickest part, perpendicular to the length.",
     [("Domestic parcels", "not more than 108 inches in length and girth combined"),
      ("USPS Ground Advantage", "not more than 130 inches in length and girth combined")])
card("noaa_chimborazo", "NOAA Ocean Service: What is the highest point on Earth as measured from Earth’s center?",
     "https://oceanservice.noaa.gov/facts/highestpoint.html",
     "Official explainer",
     "Accessed December 6, 2026. Elevations are above sea level; other sources give slightly different values for "
     "Chimborazo (the Smithsonian lists 6310 m).",
     [("Chimborazo summit", "6,268 meters"), ("Everest summit", "8,848 meters"),
      ("Chimborazo’s summit is farther from Earth’s center than Everest’s by", "over 2,072 meters"),
      ("Location", "just one degree south of the Equator")])
card("gvp_chimborazo", "Smithsonian Global Volcanism Program: Chimborazo",
     "https://volcano.si.edu/volcano.cfm?vn=352071",
     "Published volcano location", "Accessed December 6, 2026.",
     [("Latitude", "1.464°S"), ("Longitude", "78.815°W"), ("Summit elevation (GVP)", "6310 m")])
card("brit_everest", "Encyclopaedia Britannica: Mount Everest",
     "https://www.britannica.com/place/Mount-Everest",
     "Encyclopedia (secondary)",
     "Accessed December 6, 2026. The height is the 2020 China–Nepal survey value, rounded; the coordinates are for "
     "the mountain.",
     [("Latitude/longitude", "27°59′ N 86°56′ E"), ("Height", "29,032 feet (8,849 metres)")])
card("crown_can", "Crown Holdings: 11.3oz./330ml Standard beverage can",
     "https://www.crowncork.com/beverage-packaging/products/beverage-cans/113oz-330ml-standard",
     "Manufacturer specification",
     "Accessed December 6, 2026. Real cans narrow at the neck and are domed at the base; ‘211’ is the industry code "
     "for a body diameter of 2 11/16 inches.",
     [("Volume", "330ml"), ("Diameter", "66mm (211)"), ("Height", "115.2mm (408.5)"),
      ("Available in", "Europe, Middle East and Africa")])

# ---------------------------------------------------------------- Week 9
card("forestgeo_bci", "ForestGEO (Smithsonian): Barro Colorado Island forest dynamics plot",
     "https://forestgeo.si.edu/node/10417",
     "Published site description",
     "Smithsonian Tropical Research Institute ForestGEO network, accessed December 6, 2026.",
     [("Plot size", "50.00 ha, 1000 × 500 (m)"),
      ("First census (completed 1983)", "approximately 240,000 stems of 303 species of trees and shrubs more than 1 cm in diameter at breast height")])
card("brit_nile", "Encyclopaedia Britannica: Egypt – Land (the Nile delta)",
     "https://www.britannica.com/place/Egypt/Land",
     "Encyclopedia (secondary)",
     "Accessed December 6, 2026. The delta is described as fanning out from Cairo and as totally flat apart from "
     "occasional mounds.",
     [("Area of the Nile delta (Lower Egypt)", "9,650 square miles (25,000 sq km)"),
      ("Length from Cairo to the Mediterranean", "about 100 miles (160 km)"),
      ("Coastline, Alexandria to Port Said", "some 150 miles (240 km)")])
card("nps_crla", "National Park Service: Introduction to Crater Lake (statistics sheet)",
     "https://www.nps.gov/crla/planyourvisit/upload/Introduction-to-Crater-Lake-508.pdf",
     "Published lake statistics", "Crater Lake National Park, accessed December 6, 2026.",
     [("Greatest depth", "1,943 feet (592 meters)"), ("Average depth", "1,148 feet (350 meters)"),
      ("Surface area", "21 square miles (5400 ha)"), ("Widest point", "6.02 miles (9.69 km)"),
      ("Narrowest point", "4.54 miles (7.31 km)")])
card("nps_crla_vol", "National Park Service: Crater Lake (water volume)",
     "https://home.nps.gov/crla/learn/nature/crater-lake.htm",
     "Published lake facts",
     "Accessed December 6, 2026; the rank row is from the park’s FAQ page, https://www.nps.gov/crla/faqs.htm. The sentence calls 1,943 ft the ‘average depth’; the park’s statistics sheet gives "
     "it as the greatest depth, with an average depth of 1,148 ft.",
     [("Volume of water", "4.9 trillion gal (18.6 trillion L)"),
      ("Rank (park FAQ)", "the deepest lake in the United States and the deepest volcanic lake in the world")])

# ---------------------------------------------------------------- Week 10
card("fast_li", "Li and Pan (2016), The Five-hundred-meter Aperture Spherical Radio Telescope (FAST) Project",
     "https://arxiv.org/pdf/1612.09372",
     "Peer-reviewed project paper (Radio Science, doi:10.1002/2015RS005877)",
     "Di Li and Zhichen Pan, National Astronomical Observatories, Chinese Academy of Sciences. Table 1 and the "
     "introduction; the paper also splits the panels into 4300 triangular and 150 square ones.",
     [("Spherical reflector", "radius of curvature = 300 m, aperture diameter = 500 m"),
      ("Illuminated parabolic aperture", "Diameter = 300 m, Area ≈ 7 × 10⁴ m²"),
      ("Panels", "4500"), ("Site", "Dawodang, Guizhou province, southwestern China")])
card("brit_colosseum", "Encyclopaedia Britannica: Colosseum",
     "https://www.britannica.com/topic/Colosseum",
     "Encyclopedia (secondary)", "Accessed December 6, 2026.",
     [("Overall size", "620 by 513 feet (189 by 156 meters)"), ("Seating", "some 50,000 spectators")])
card("turismo_colosseo", "Turismo Roma (City of Rome): The Flavian Amphitheatre (The Colosseum)",
     "https://turismoroma.it/en/places/flavian-amphitheatre-colosseum",
     "Official tourism description", "Accessed December 6, 2026.",
     [("Size", "189 meters long, 156 meters wide, over 48 meters high"), ("Ground area", "24,000 square meters"),
      ("Spectators", "about 50,000")])
card("structurae_colosseum", "Structurae: Colosseum (technical data)",
     "https://structurae.net/en/structures/colosseum",
     "Engineering database (secondary)",
     "Accessed December 6, 2026. Other sources give the arena as 86 × 54 m or 87.5 × 54.8 m.",
     [("Arena length", "87 m"), ("Arena width", "55 m"), ("Overall length × width", "188.1 m × 156 m")])

SOURCES = S
