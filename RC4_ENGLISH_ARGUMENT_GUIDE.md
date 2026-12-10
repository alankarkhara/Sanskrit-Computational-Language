# RC4 English argument and stance review

    python -m core080.clause_interpretation_rc4 rc4_examples/english_argument_review.txt

The clause reviewer includes `argument_review`, retaining exact spans for each locally recognized argumentative relationship:

- **Contrastive framing:** the material on the de-emphasized side is not necessarily false; the author foregrounds the other description.
- **Attribution with disagreement:** the text distinguishes a person's claims, including supported continuations, from a narrator who explicitly declines to endorse that theory.
- **Synopsis:** a topic-headed sequence of short outline entries remains an outline, not a collection of verified facts or a full argument.
- **Rhetorical rejection:** a proposed explanation, explicit negative self-answer and follow-up challenges can support a rhetorical reading of question marks. A standalone question or an interviewer seeking an answer does not satisfy this frame.
- **Rhetorical support:** a hypothetical premise and related questions can support a stated plausibility conclusion without asserting the premise or converting the question into an instruction.
- **Criticized examples:** an explicit critique of sample selection distinguishes examples raised for criticism from views endorsed by the author. An illustrative question can extend the same argument.

The SCL `argument_question_usage` rule requires a local answer/stance and a supporting question sequence. Quoted speech or missing evidence is not silently converted to present intent. An inline quoted term can be part of an ordinary author's question; it is not itself a quoted claim. These are bounded linguistic hypotheses, not unrestricted rhetorical analysis, facts or executable actions.

Thirteen separately frozen developer-authored cases test both the supported frames and nearby negatives; they are not included in the exposed 32-target score.
