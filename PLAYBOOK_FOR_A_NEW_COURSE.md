# Guidelines for an application-based course website

**A playbook for a new course.** Abhinav Jha. Collected from the Math 21 and Math 22 websites, December 2026.

## How to use this file

Fill in Part 1, then give the whole file to an AI assistant, or to a person, at the start of a new course. Attach the syllabus, the existing worksheets with solutions, and, if possible, a copy of the `math21-applications` repository, whose code can be reused.

Working examples:

- [The World in Rows and Columns](https://jha-abhinav.github.io/math21-applications/) (Math 21, linear algebra)
- [Around the World in Several Variables](https://jha-abhinav.github.io/math22-applications/) (Math 22, several variables)

Credit the original design if you reuse its code or structure (MIT License).

---

## Part 1. About this course (fill in)

- **Course, number, and level:**
- **Who takes it (majors, background, prerequisites):**
- **Weeks to cover:**
- **Topic of each week:**
- **Core skills of each week (or attach the worksheets that define them):**
- **Free textbook to link to:**
- **Problems per week (Math 21 and 22 have 3):**
- **Name of the collection:**
- **Places or topics to include, and to avoid:**
- **Local place to include (for UCSC: Santa Cruz):**
- **Precision for decimal answers:**
- **PDF worksheets and solutions wanted (yes/no):**
- **Where the site will be hosted:**
- **Name and credit line:**

---

## Part 2. The main rules

1. The aim is complete understanding. Students should be able to say why the mathematics answers the question, not only get the answer.
2. Every problem is one straight line of reasoning. Do not separate "work on paper" from "enter on the website". Write a short paragraph of paper work, then directly below it the boxes that check exactly that work. Then go to the next step.
3. Ask for nothing on paper that the website cannot check, and ask for nothing on the website that the paragraph above did not prepare.
4. Every question can be answered from what the page gives. If it needs a value, the question says where that value is: "use the published values" or "use your matrix from Step 1".
5. No repetition. Say each thing once, in the place where it is needed.
6. Be precise and short. Every sentence must add something to the explanation. Students should not feel overwhelmed; they should understand.
7. Write the way people in the field talk about the problem: an agronomist, a ship's captain, a pharmacist. Then say what that idea is in the mathematics.
8. Follow established good practice for explaining (Part 4).
9. The website must be accessible under the ADA, and so must the PDFs (Part 7).
10. Use real problems with real published data, and name every source (Part 5).
11. Show me one finished week first. Do the rest only after I approve it.
12. Show me work as a website that I can open and use, not as a description.
13. Nothing goes live until I have reviewed it.
14. When all weeks are done, review everything again and clean up the code.
15. On GitHub, work like a good programmer (Part 9).

---

## Part 3. The shape of a problem

### Top of the problem

- Title and place, with one openly licensed photograph.
- Context, 30 to 70 words: the real place or object, why someone there cares, and the question a non-specialist would ask.
- Published values: one fact per line, with units.
- Assumptions: one simplification per line, labeled as an assumption.
- Links to the sources.

### Then four to six steps. Each step has, in this order:

1. A title that states the link between the two sides ("Each nutrient is a row"). It never gives away an answer.
2. "In the field": how a specialist thinks about this step.
3. "In the mathematics": the same idea in the language of the course. It must add something. Leave it out where the mathematics plays no part. Give both labels names that suit the problem, such as "On the river" and "In the matrix", or "At sea" and "In the calculus".
4. The question, which names its data.
5. The answer boxes, with units.
6. Hints, shown one at a time. The first names the idea and the next gives a concrete start. No hint gives the answer.
7. The step worked out, hidden until the student opens it. It shows the decisive lines and ends with what they mean.

### End of the problem

- "What you have found": two or three sentences that answer the opening question, and say where the model and reality differ.

### Further rules

- Each step uses the result of an earlier step, so that the order matters.
- Show the figure of the model only after the step in which students work it out, "to compare with yours". Never show the equations or the figure before that.
- At least one question in each problem asks "why". Its wrong options must be ones a student could believe.
- Check that no published value, figure, caption, title, or later question gives a result away.

### Example of one step (Math 21, Week 2)

> **Step 3. The agronomist's order of work is back substitution**
>
> **In the field.** Without the complex, all the phosphate must come from DAP, so DAP is settled early. It brings nitrogen too. The agronomist credits that nitrogen and lets urea supply the rest.
>
> **In the matrix.** Set $c = 0$ and solve the rows from the bottom up. Each row then contains one unknown that you have not yet found. This is *back substitution*.
>
> Use your matrix from Step 1 to find $m$, $d$, and $u$ when $c = 0$.
>
> `m = [    ] kg/ha     d = [    ] kg/ha     u = [    ] kg/ha`
>
> **Hint 1.** The last two rows read $0.60m = 50$ and $0.46d = 50$.
>
> **Hint 2.** The N row then reads $0.46u = 150 - 0.18d$. Urea supplies most of the nitrogen, but not all of it.
>
> **Worked out.** $m = 50/0.60 = 83.33$ and $d = 50/0.46 = 108.70$, rounded. That DAP carries $0.18 \times 108.70 = 19.57$ kg of N, so $u = (150 - 19.57)/0.46 = 283.55$.

---

## Part 4. How to write

1. Go from the concrete to the abstract, and say how the two are linked.
2. Begin a sentence with what the reader already knows. End with what is new. The next sentence can then start there.
3. One idea in each step.
4. Explain a technical word once, where it first appears, in italics. Then use that same word every time. Do not switch between synonyms.
5. Say why, not only what: "DAP brings nitrogen too, so it is settled first."
6. Cut any sentence that a student could lose without losing understanding.
7. Choose the exact statement over the smooth one. If something is true only under a condition, give the condition.
8. Never write "clearly", "obviously", "easy", "just", or "simply".
9. Name the physical quantity and its units before the formula.
10. Use plain words, active voice, and one spelling (American).
11. No hype, and no "largest" or "first" unless a source says so.
12. The introduction to a week is 30 to 80 words: the one idea that the problems share.

When the style is not settled, write the same step in several versions, of different length and tone, and let me choose.

**Sources behind these rules**

- Pashler et al., *Organizing Instruction and Study to Improve Student Learning* (Institute of Education Sciences, 2007)
- Fyfe, McNeil, Son, and Goldstone, "Concreteness fading in mathematics and science instruction" (*Educational Psychology Review*, 2014)
- Gopen and Swan, "The Science of Scientific Writing" (*American Scientist*, 1990)
- Mayer, *Multimedia Learning*, 3rd ed. (Cambridge, 2021)

---

## Part 5. Topics, data, and sources

1. List the core skills of the course first. Every core skill must be practiced in a required step. Applications are added to the skills; they do not replace them.
2. Choose settings in which the mathematics is the natural way to answer a real question. Do not decorate a routine exercise.
3. Spread the settings over the world and over fields. Do not use the same place twice.
4. Take values from authoritative sources: agencies, observatories, manufacturers, peer-reviewed papers, official rules.
5. Open the source and read the exact row or sentence. Never cite something you could not open. Never invent data, quotations, or history.
6. For each source, record the title, address, who published it, the date it was read, a note on its limits, and the values used. These become the "Data and sources" page and the CSV downloads.
7. What is not published is an assumption, and is labeled as one.
8. Use only photographs in the public domain or under CC0, CC BY, or CC BY-SA. Look at each one, and give its author, license, and link.
9. Credit data, photographs, software, textbooks, and teaching ideas on an Acknowledgements page.

---

## Part 6. The website

1. Plain static pages that work without a server: a home page, one page for each week, Data and sources, Acknowledgements, and Accessibility.
2. Privacy: no accounts, no tracking, nothing sent anywhere, and nothing loaded from other sites. Progress stays in the student's browser.
3. The answer checker accepts any correct form: 3/2, 1.5, and 6/4 are the same. Formulas are compared at sample points. A row of a matrix that stands for an equation may be multiplied by any nonzero number. If a box needs a certain precision, it says so.
4. A wrong answer gets a message that says which boxes to look at again.
5. Kinds of answer: a matrix of boxes, one or more boxes with units, a formula, or a choice.
6. One source for each week produces the page, the data, and the PDFs, so that they always agree.
7. What belongs to one course alone (name, readings, credits) is in one file. The rest of the code is the same for every course.
8. PDFs for each week: a student worksheet with room to work, and solutions. Both follow the order of the website.
9. Figures are drawn from the equations of the model, with large labels, no overlapping text, and the notation of the problem.

---

## Part 7. Accessibility (ADA)

Meet WCAG 2.1, Level AA, from the start. For the PDFs, meet PDF/UA-1.

### Pages

1. Everything works with the keyboard alone, and the focus is visible.
2. Formulas carry MathML, so that screen readers can read them.
3. Every answer box has a spoken name that says which entry it is. Results and hints are announced.
4. Contrast is at least 4.5:1 for text, including text in figures, and 3:1 for the edges of boxes.
5. Color is never the only sign. Lines in a figure also differ in their dashes or have a label.
6. Every figure and photograph has a description in words.
7. Pages work at a width of 320 px and with wider text spacing, without sideways scrolling. Long formulas may scroll by themselves.
8. An Accessibility page says how to use the site, what is not yet perfect, and whom to contact.

### PDFs

9. Tag headings, paragraphs, lists, tables with header cells, links, and figures. Write every formula out in words.
10. Set the title and the language, and add an outline.

### Testing

11. Run axe-core on every page and veraPDF (PDF/UA-1) on every PDF.
12. Software finds only part of the problems. Before the term, have a person use some pages and one PDF with a screen reader. Do not claim full compliance before that.

---

## Part 8. Checking

1. Derive every answer again, independently, in a computer algebra system from the published values. Never copy the expected answer.
2. Recompute the arithmetic printed in the text, and check the rounding.
3. Test the answer checker: it accepts every right answer and its rounded form, and rejects wrong ones.
4. Check by script that every question names its data, that no text is too long, and that every link, image, file, and credit works.
5. Open every page in a browser with all hints and steps shown. There are no formula errors.
6. Look at every figure, and at sample pages of the website and the PDFs.
7. Read all problems from start to finish as a student would.
8. Report honestly what was tested, what was not, and what is uncertain. If an argument or a value is wrong, say so. Correct is better than agreeable.

---

## Part 9. GitHub and clean code

1. Work on a branch, never directly on main.
2. Make small commits. Each has one purpose and a clear message that says what changed and why, and each has been tested.
3. Open a pull request for my review. The checks run on it automatically.
4. Only merging to main changes the live site, and only I do that.
5. Remove unused code, old formats, and leftover files.
6. Keep these files up to date: README (how to build and change the site), a writing guide, a review log (what was checked and what is open), data sources, and which step practices which skill.

---

## Part 10. Order of work

1. Read the course materials. Ask me about anything in Part 1 that is missing.
2. List the skills of each week. Propose settings and sources. I choose.
3. Build one week completely, and give it to me as a website.
4. Revise it until I approve it. That week is the standard.
5. Write the other weeks to that standard, and check each one as it is finished.
6. Check the whole site, including accessibility, and read it all again.
7. Clean up the code and the documents.
8. Give me the finished site to review.
9. Open the pull request when I approve. I merge it.

**Done means:**

- every core skill is practiced in a required step
- every answer has been derived independently
- every question names its data, and nothing is said twice
- every page and PDF passes its accessibility check
- a person has tried it with a screen reader
- I have reviewed it

---

## Part 11. Mistakes to avoid (these happened)

- A checklist for paper beside separate answer boxes. Students cannot tell what belongs to what.
- A question that needs a value the student cannot find.
- The same fact in the context, the data, the hint, and the solution.
- Figures, captions, or data that show the answer before it is asked for.
- Asking "by what factor does it fall" when the answer is the ratio 1/2.
- Correct final answers with a wrong last digit in the steps before them.
- Claims that no source supports.
- Long formulas cut off in narrow boxes, and labels on top of lines.
- Formulas that a screen reader cannot read, and figures that depend on color.

---

## Short prompt to start with

> "Read the attached guidelines and my course materials. First list the core skills of each week, and ask me about anything missing in Part 1. Then propose problems and sources for one week. After I choose, build that week completely as a website that I can open. Do not start the other weeks until I approve it, and publish nothing without asking me."
