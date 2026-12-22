"""What belongs to this course alone. The other generators, scripts, styles, and tests are the same files in the
Math 21 and Math 22 repositories: change them in one, copy them to the other."""

NUMBER = 22
TITLE = "Around the World in Several Variables"
REPO = "math22-applications"                  # the name in the site's address
STORE = "math22-several-variables-v1"         # where a browser keeps the answers; must differ from the sibling sites
SUBJECT = "calculus"
OPENSTAX = "https://openstax.org/books/calculus-volume-3/pages/"  # the free textbook that the weeks link to
SYMBOL = "∂"
READINGS = ('<a href="https://openstax.org/details/books/calculus-volume-3">OpenStax <cite>Calculus Volume 3</cite></a> (chapters 2, 4, and 5, free) and '
            '<a href="https://scholarworks.gvsu.edu/books/19/"><cite>Active Calculus Multivariable</cite></a> (free).')
TEXTBOOKS = [
    ("https://scholarworks.gvsu.edu/books/19/", "Active Calculus Multivariable", "Steven Schlicker, David Austin, and Matthew Boelkins (CC BY-NC-SA 4.0)",
     "The textbook used in several recent UCSC Math 22 sections; motivating questions and insistence on units."),
    ("https://openstax.org/details/books/calculus-volume-3", "Calculus Volume 3", "OpenStax (Gilbert Strang, Edwin Herman, and contributors)",
     "The free readings linked from every worksheet."),
]

HERO = {
    "eyebrow": "Math 22 · Calculus of several variables · Real data",
    "title": "Take several variables<br>around the world.",
    "text": "Nine weeks of real questions, from a Swiss funicular to the Okavango Delta and from Typhoon Tip to China’s Sky Eye. "
            "Use published data to practice partial derivatives, gradients, optimization, and multiple integrals.",
    "map": "World map with a dot for each place the problems visit, from Taranaki in New Zealand to Santa Cruz, and from Chimborazo to Mount Fuji",
}
ENTRY_TIPS = ["Any correct form of a formula is accepted. Use the letters of the problem, and write a square root as sqrt(x) and a power as x^2."]
MAP_BOTTOM = 50  # how much of the southern edge the home-page map leaves out
CONVERSIONS = "1 ft = 0.3048 m · 1 in = 2.54 cm · 1 atm = 101,325 Pa = 1.01325 bar · 1 hPa = 100 Pa · 1 km³ = 10¹² L · 1 ha = 10,000 m²"

COURSE_NOTE = ("The weekly topics follow the UCSC catalog description of Math 22, Introduction to Calculus of Several Variables (functions of several variables, partial derivatives, the chain rule, "
               "gradients and directional derivatives, maxima and minima with Lagrange multipliers, double and triple integrals, change of variables, surface area and volumes), "
               "and the order of recent public Math 22 syllabi.")
TITLE_NOTE = ("The collection’s name follows its sibling, <i>Around the World in 80 Integrals</i>, and through it Jules Verne’s <i>Around the World in Eighty Days</i>. "
              "The weekly subtitles borrow from John Steinbeck (<i>Of Mice and Men</i>), Thomas Hardy (<i>Far from the Madding Crowd</i>), Jane Austen (<i>Sense and Sensibility</i>), Aldous Huxley (<i>Brave New World</i>), "
              "Charles Dickens (<i>Great Expectations</i>), Ernest Hemingway (<i>The Sun Also Rises</i>), Gabriel García Márquez (<i>Love in the Time of Cholera</i>), E. M. Forster (<i>A Room with a View</i>), "
              "and Jules Verne again (<i>Twenty Thousand Leagues Under the Seas</i>).")

# Where each of a week's four skills is practiced (p = problem)
SKILL_MAP = {
 2: ["p1 steps 1 and 2; p2 step 1", "p1 steps 1, 3, and 4; p2 step 4", "p2 step 2; p3 step 1", "p3 steps 1 to 4"],
 3: ["p1 steps 1 and 3; p3 step 1", "p1 steps 2 and 4; p2 steps 1, 2, and 4; p3 step 2", "p1 step 3; p2 step 3", "p3 steps 3 to 5"],
 4: ["p1 steps 2 and 3; p2 steps 2 and 3; p3 steps 2 and 3", "p1 step 5; p2 steps 3 and 5; p3 steps 2 and 3", "p1 step 4", "p1 step 5; p2 step 4; p3 steps 4 and 5"],
 5: ["p1 steps 2 and 3", "p1 steps 3 to 5; p2 steps 2 to 5", "p3 steps 1 to 3", "p3 steps 2 and 3"],
 6: ["p1 step 1; p2 step 1; p3 step 1", "p1 steps 3 and 5; p2 step 2", "p1 steps 2 and 4; p2 step 3; p3 steps 3 and 4", "p2 step 2; p3 steps 2 to 5"],
 7: ["p1 step 2; p2 step 1; p3 step 2", "p1 step 4; p2 steps 2, 3, and 5", "p1 steps 1 to 5", "p3 steps 3 to 5"],
 8: ["p1 step 1; p2 step 2; p3 step 1", "p1 steps 2, 3, and 5; p2 steps 3 and 4; p3 steps 2 and 3", "p1 step 4; p3 step 2", "p1 step 2; p2 step 2; p3 step 4"],
 9: ["p1 steps 1 and 4", "p1 steps 2, 3, and 5; p2 step 4", "p2 steps 1 to 3", "p3 steps 1 to 3"],
 10: ["p1 steps 1 to 4", "p2 steps 1 to 4", "p3 steps 1 to 5", "p1 step 4; p2 steps 1 and 5; p3 step 2"],
}
