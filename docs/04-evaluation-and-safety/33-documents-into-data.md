# 33. Documents into data: reading order, checks and the review queue

Most real RAG does not start with a text file. It starts with a PDF of an invoice, a scanned form, a bank statement or a lab report. This chapter is about turning one of those into a record you can act on, and about the honest answer when you cannot: send the field to a human, with the page and the box it came from.

## A PDF is not text

Three different things arrive under the name "PDF":

- **A text layer.** Someone exported from a word processor. Text and positions are real, and extraction is close to exact.
- **A scan.** An image with no text. Everything depends on OCR, and every OCR character is a guess with a confidence attached.
- **A hybrid.** A scan with an invisible OCR layer added later, which is the most dangerous of the three because it looks like the first.

What you get from either is blocks: a rectangle, a page number, text, and a confidence. Positions are what you have; reading order is something you have to reconstruct. A PDF does not store "this paragraph comes next", it stores where the glyphs sit.

## Reading order before field extraction

Sorting every block by vertical position and then horizontal position interleaves two columns. In `examples/04-evaluation-and-safety/doc_pipeline.py`, the naive sort on the invoice produces:

```
Date: 15/12/2026
Payment terms: 15 days
GSTIN: 27ABCDE1234F1Z5
Bill to: Kirti Stores, Pune
```

The two columns are woven together. Cluster blocks into columns by horizontal position, order the columns left to right, and order each column top to bottom, and the same page reads correctly:

```
Invoice No: INV/2026/0841
Date: 15/12/2026
GSTIN: 27ABCDE1234F1Z5
Bill to: Kirti Stores, Pune
```

Headers and footers need excluding too. A page number sitting at the top of every page becomes, to a naive pipeline, the most prominent line in the document.

## Anchors first, patterns second

A regex over the whole document finds the wrong thing. `total\s*:?\s*([\d,]+\.\d{2})` matches inside "Subtotal", so a pipeline that looks for the total finds the subtotal first and reports it as the total. The example hit exactly that, and the fix was a word boundary, not a better pattern.

The shape that works is anchor then value: the label locates the field, the pattern constrains the value, and the block's position gives you the provenance.

Two details that cause real money errors:

- **Parse amounts to minor units and keep them as integers.** `int(Decimal("2,048.50".replace(",", "")) * 100)` gives 204850 paise. Floating point gives 204849.99999999997 and a failed reconciliation at 3am. Handle the grouping your documents use, including Indian grouping (`1,23,456.00`), and strip currency prefixes before parsing.
- **A date is ambiguous until proven otherwise.** `05/12/2026` is 5 December or 12 May. A day above 12 disambiguates the whole document; a day at or below 12 does not. Code cannot resolve a locale question, so either the source tells you the locale or the field goes to review. Guessing here is how a payment lands in the wrong month.

## Checks the document implies about itself

This is the part that catches OCR errors better than confidence ever does, because the document carries its own arithmetic:

- line items sum to the subtotal
- subtotal plus tax equals the total
- quantity times rate equals the line amount
- identifiers match their published shape (a GSTIN is 15 characters in a fixed structure)
- the date parses and is plausible

In the example, a single misread digit in the total (`2,417.28` instead of `2,417.23`) breaks the sum by five paise, and the check catches it. Confidence would not have: the block carrying that total was read at 0.95. Confidence measures how sure the OCR is about the characters it saw, not whether the number is right.

Run the checks in both directions where you can. A total that matches its parts is evidence; a total that matches by accident is rare, and a line-item check that never fires is a check you have not tested.

## Confidence is a routing signal, not a truth

Per field, combine three things: the block's OCR confidence, the strength of the rule that matched (a strict pattern is worth more than a loose one), and whether any check failed. A failed check zeroes the field's confidence, whatever the OCR said.

Then route: below the threshold, the field goes to a person with its page and vertical position, so the reviewer can look at the box rather than re-read the document. The clean scan in the example produces a complete record and an empty review queue. The bad scan produces three failed checks and six items in the queue: a smudged GSTIN at 0.61, a line item at 0.72, the total that does not add up, the identifier that no longer matches its shape, and the date that now reads two ways.

A field in the review queue is not a failure. A field that is wrong and looks confident is.

## Tables

Cell grids, merged headers, wrapped text and numbers that lost their decimal point are where document pipelines go to die. If a table drives money, check the table's arithmetic against the stated totals, and treat a mismatch as a document-level failure rather than a cell-level one.

If the document set has more than a handful of layouts, the work is a pipeline with a template per layout and an eval set, not a prompt. That is a different project size, and worth saying out loud before someone promises it in a week.

## Where a model helps, and where it hurts

A vision model reading a page is good at layout and bad at arithmetic, and unreliable on long digit strings. Use it to propose structure (which region is the table, which block is the ship-to address) and let code verify the result: schema validation (chapter 27) and the extract-validate-retry loop (chapter 13). Never let the model compute the total. It will be right most of the time, and "most of the time" is the wrong property for a number that moves money.

## The eval you need before trusting any of it

Field-level precision and recall on fifty real documents, per field, with the review queue counted as its own outcome:

- correct
- wrong
- sent to review

A pipeline at 92% correct, 7% reviewed and 1% wrong is better than one at 97% correct, 0% reviewed and 3% wrong, if the wrong fields are the ones that cost money. Report all three numbers or the review queue will quietly be counted as success.

## Try it

`examples/04-evaluation-and-safety/doc_pipeline.py` runs offline. It prints the naive and the column-aware reading order, extracts an invoice into a record, runs seven checks, and shows the review queue for a clean scan and for a bad one. The bad scan differs by one digit, one letter and one confidence.

## Check yourself

1. Why does sorting blocks by position fail on a two-column page, and what replaces it?
2. Your total check passes but the invoice is wrong. What else could be wrong that the check cannot see?
3. A field has OCR confidence 0.98 and fails the arithmetic check. What do you route, and why?
4. Why is "97% of fields extracted correctly" an incomplete claim?
