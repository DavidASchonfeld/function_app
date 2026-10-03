// Turns an agent's reply text into simple blocks the page can show safely.
// Genie writes a little Markdown: paragraphs, "- " bullet lists and **bold**. Only that is
// understood; everything else stays plain text. The result is data, not HTML, so nothing an
// agent writes can inject markup into the page (no innerHTML anywhere).
//
// Returns [{ type: "paragraph", spans }, { type: "list", items: [spans, ...] }],
// where spans = [{ text, bold }]. Rendered by components/RichText.vue.

// Regular expressions (patterns that text is checked against, written between two slashes).

// A bullet at the start of a line: "- item", "* item" or "• item".
//   ^      the start of the line
//   \s*    any spaces before the bullet (for indented lists)
//   [-*•]  one bullet character: -, * or •
//   \s+    at least one space after it
const BULLET_PATTERN = /^\s*[-*•]\s+/;

// Bold text: **like this**.
//   \*\*   two asterisks (the backslash means "a real *", because * alone has a special meaning)
//   (.+?)  the text in between, as little as possible, so "**a** and **b**" is two bold parts, not one.
//          The brackets "capture" it: the match remembers this part separately (see match[1] below).
//   \*\*   the two closing asterisks
//   g      "global": find every bold part in the line, not just the first
const BOLD_PATTERN = /\*\*(.+?)\*\*/g;

/** Split one line into plain and bold pieces: "a **b** c" -> [a ][b, bold][ c]. */
function toSpans(line) {
  const spans = [];
  let plainTextStart = 0; // where the plain text before the next bold part begins

  for (const match of line.matchAll(BOLD_PATTERN)) {
    // Each match describes one bold part found in the line:
    //   match[0]     the WHOLE text that matched, asterisks included: "**746,495 fossils**"
    //   match[1]     just the part inside the brackets of the pattern, without asterisks: "746,495 fossils"
    //   match.index  where in the line the match starts
    const wholeMatch = match[0];
    const boldText = match[1];

    // The plain text between the previous bold part (or the line's start) and this one.
    if (match.index > plainTextStart) {
      spans.push({ text: line.slice(plainTextStart, match.index), bold: false });
    }
    spans.push({ text: boldText, bold: true });
    // Carry on after the closing asterisks: skip over the whole match, asterisks and all.
    plainTextStart = match.index + wholeMatch.length;
  }

  // Whatever plain text is left after the last bold part.
  if (plainTextStart < line.length) {
    spans.push({ text: line.slice(plainTextStart), bold: false });
  }
  return spans;
}

export function parseRichText(text) {
  const blocks = [];
  for (const line of text.split("\n")) {
    if (!line.trim()) continue; // skip empty lines

    if (BULLET_PATTERN.test(line)) {
      const item = toSpans(line.replace(BULLET_PATTERN, "")); // the item's text, without its bullet
      // If the block just before this is a list, this bullet belongs to it; otherwise start a new list.
      // .at(-1) means "the last item" (negative numbers count from the end), here the latest block.
      const previousBlock = blocks.at(-1);
      if (previousBlock?.type === "list") previousBlock.items.push(item);
      else blocks.push({ type: "list", items: [item] });
    } else {
      blocks.push({ type: "paragraph", spans: toSpans(line) });
    }
  }
  return blocks;
}
