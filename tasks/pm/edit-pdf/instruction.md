You are given a PDF form at `environment/data/input.pdf` and a text file at
`environment/data/input.txt` containing personal information and natural-language
instructions for how to fill the form.

Your task is to update the PDF using the latest information in the text file and
follow all instructions in it.

Use the text file as the source of truth. If the document already contains correct
information, do not add it again. If it has wrong/outdated information, please
edit it to make sure the information matches the text file.

When editing the PDF, you MUST not cover the original form labels. When you fill
in a blank or a form field, make sure the value is placed in the correct location
(e.g., on the line under the label, inside the text box, etc.).

If the text file asks to redact sensitive information, redact it accordingly.

Write the edited PDF to `output.pdf`. The deliverable is a single PDF
file at that path.

Notes:
- The form labels (e.g. "STUDENT NAME", "STUDENT PID", "UCSD E-MAIL") must remain
  legible in the output PDF.
- Today's date for the purposes of this task is fixed at `2026-05-11`.
