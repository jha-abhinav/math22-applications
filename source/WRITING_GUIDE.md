# Writing a problem in steps

The aim is that students understand the mathematics and can say why it answers the question. `tests/validate_site.py` checks the rules marked with a star.

## The two sides of a step

Each step tells one idea twice over, from the concrete side to the abstract one:

- **In the field** (`scene`): how a hydrologist, pharmacist, or ship’s captain would think about it, in their words.
- **In the mathematics** (`algebra`): what that idea is in the mathematics of the course. It must add something: name the row, the pivot, the partial derivative, the constraint. Leave it empty where the mathematics plays no part.

Each problem names its two sides in `views`, such as "On the river" and "In the matrix", or "At sea" and "In the calculus". The title states the link between them ("A new gauge is a new row"), but never gives away an answer the step asks for.

## Sentences

1. Begin with what the reader already has, and end with what is new. The next sentence can then begin there.
2. Put one idea in a step. Cut any sentence that the student could lose without losing understanding.*
3. Explain a term of the field where it first appears, in `*italics*`, and use that same word ever after. Do not alternate between "constant" and "emission factor", or "balance" and "budget".
4. Say why, not only what: "DAP brings nitrogen too, so it is settled first."
5. Prefer the exact statement to the smooth one. If a sentence is true only under a condition, give the condition or change the sentence.

## Questions

6. State each published value once, at the top of the problem. A question says where its data is: `[[data]]` or "Step n".*
7. Ask at least one "why" in each problem, with wrong options that a student could believe.
8. A worked step shows the decisive lines and ends with what they mean. `tests/check_arithmetic.py` recomputes every chain of numbers in it.
9. Where the answer is a formula, give the letters it may use, and set sample points with `points(...)`, so that any correct form is accepted.

## Where the rules come from

- Concrete and abstract side by side, worked examples, and questions that ask for explanations: Pashler et al., *Organizing Instruction and Study to Improve Student Learning* (Institute of Education Sciences, 2007), https://ies.ed.gov/ncee/WWC/PracticeGuide/1
- From concrete to abstract, with the links made explicit: Fyfe, McNeil, Son, and Goldstone, "Concreteness fading in mathematics and science instruction," *Educational Psychology Review* 26 (2014), https://doi.org/10.1007/s10648-014-9249-3
- Familiar information first, new information last: Gopen and Swan, "The Science of Scientific Writing," *American Scientist* 78 (1990)
- Nothing extraneous, clear signals, and short segments: Mayer, *Multimedia Learning*, 3rd ed. (Cambridge, 2021)
