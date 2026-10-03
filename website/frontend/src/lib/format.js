// Turns raw values from agents into text that's easy to read. Used by the result table.
// Genie returns every value as a string (or null), so numbers are detected, not typed.

// A "regular expression" (the text between the two slashes): a pattern that text is checked against.
// This one matches a whole number or decimal, like "41212", "-3" or "2.5", and nothing else:
//   ^       the very start of the text
//   -?      an optional minus sign
//   \d+     one or more digits
//   (\.\d+)?  optionally, a dot followed by one or more digits
//   $       the very end of the text (so "12 fossils" doesn't count as a number)
const NUMBER_PATTERN = /^-?\d+(\.\d+)?$/;

// Formats numbers the way the visitor's browser language writes them. In English that means a
// comma every three digits ("41,212"); in German it would be "41.212". undefined = "use the
// browser's language". At most 2 digits after the decimal point, so 3.14159 shows as "3.14".
const numberFormat = new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 });

export function isNumeric(value) {
  return typeof value === "string" && NUMBER_PATTERN.test(value.trim());
}

/** A column is numeric if every non-empty value in it is a number (so it can be right-aligned). */
export function numericColumns(columns, rows) {
  return columns.map((_, index) => {
    const values = rows.map((row) => row[index]).filter((value) => value !== null && value !== "");
    return values.length > 0 && values.every(isNumeric);
  });
}

/** "41212" -> "41,212"; empty values get a dash so blank cells don't look like a mistake. */
export function formatCell(value, numeric) {
  if (value === null || value === "") return "—";
  // Number(value) turns the text "41212" into the number 41212; numberFormat.format() then
  // writes it back as text with the commas added (see numberFormat above).
  return numeric ? numberFormat.format(Number(value)) : value;
}

/** "geo_age_era" -> "Geo age era", so column names read like words. */
export function formatColumnName(name) {
  // Swap every "_" for a space, then remove spaces at the start and end: "geo_age_era" -> "geo age era".
  const words = name.replaceAll("_", " ").trim();

  // This is a "ternary": JavaScript's one-line if/else, written  condition ? valueIfTrue : valueIfFalse
  // (in Python: valueIfTrue if condition else valueIfFalse).
  //   condition:    words   -> true if there's any text left (an empty name gives "", which counts as false)
  //   if true:      words[0] is the first letter (counting starts at 0), made uppercase ("G"),
  //                 + words.slice(1), which is everything from the second letter on ("eo age era")
  //   if false:     a dash, so an unnamed column still has a visible heading
  return words ? words[0].toUpperCase() + words.slice(1) : "—";
}

/** "1 row" / "12 rows": the count with commas, plus the right word for one or many. */
export function formatCount(count, singular, plural = `${singular}s`) {
  return `${numberFormat.format(count)} ${count === 1 ? singular : plural}`;
}
