// Sample data shown when the backend can't be reached ("demo mode"), so the site can still be
// shown and designed without Databricks. The answers are real replies from the Fossils Genie
// Agent, saved on 2026-10-02 (long results cut to the first 12 rows).
// Used by App.vue: DEMO_AGENTS replaces the agent list, askDemoAgent replaces api.askAgent,
// and DEMO_PRELOADED_QUESTIONS are shown, already answered, when the page opens.

// Pretend to think for a moment, so the waiting state can be seen in demo mode too.
const DEMO_DELAY_MS = 1200;

const FOSSILS_STARTERS = [
  "How many fossils are in the collection?",
  "Which geologic era has the most specimens?",
  "Which countries were the most fossils collected in?",
  "What are the most common taxonomic names?"
];

export const DEMO_AGENTS = [
  {
    id: "fossils",
    name: "Fossils",
    provider: "genie",
    description: "Paleobiology specimen records from the Smithsonian National Museum of Natural History.",
    starter_questions: FOSSILS_STARTERS,
  },
];

// Shown already answered in demo mode, so the first view is a real conversation.
// slice(0, 2) = the first two starter questions (positions 0 and 1; it stops before position 2).
export const DEMO_PRELOADED_QUESTIONS = { fossils: FOSSILS_STARTERS.slice(0, 2) };

const DEMO_REPLIES = {
  "How many fossils are in the collection?": {
    "conversation_id": "demo",
    "text": "There are **746,495 fossils** in the collection, as shown by the total count in the data. This represents the complete number of fossils currently recorded.",
    "sql": "SELECT COUNT(*) AS total_fossils FROM `workspace`.`default`.`nmnh_paleo_structured`",
    "columns": [
      "total_fossils"
    ],
    "rows": [
      [
        "746495"
      ]
    ],
    "suggested_questions": [
      "How many fossils are there in each taxonomic class?",
      "What are the top 5 countries with the most fossils in the collection?",
      "How many fossils belong to the taxonomic kingdom 'Animalia'?"
    ]
  },
  "Which geologic era has the most specimens?": {
    "conversation_id": "demo",
    "text": "The geologic era with the most specimens is **Cenozoic**, with a total of **281,009 specimens**. This is the highest specimen count among all geologic eras in the dataset.",
    "sql": "WITH era_counts AS (\n  SELECT `geo_age_era`, COUNT(*) AS specimen_count,\n         RANK() OVER (ORDER BY COUNT(*) DESC) AS rank\n  FROM `workspace`.`default`.`nmnh_paleo_structured`\n  WHERE `geo_age_era` IS NOT NULL\n  GROUP BY `geo_age_era`\n)\nSELECT `geo_age_era`, specimen_count\nFROM era_counts\nWHERE rank = 1;",
    "columns": [
      "geo_age_era",
      "specimen_count"
    ],
    "rows": [
      [
        "Cenozoic",
        "281009"
      ]
    ],
    "suggested_questions": [
      "What are the specimen counts for each geologic era?",
      "How many specimens are from the Mesozoic era?",
      "How many specimens are from the Paleozoic era?"
    ]
  },
  "Which countries were the most fossils collected in?": {
    "conversation_id": "demo",
    "text": "A few representative values include:\n- **United States**: 443,151 fossils collected\n- **Canada**: 39,003 fossils collected\n- **Panama**: 8,607 fossils collected\n- **Dominican Republic**: 6,303 fossils collected\n- **Mexico**: 3,825 fossils collected",
    "sql": "SELECT `country`, COUNT(*) AS fossil_count, RANK() OVER (ORDER BY COUNT(*) DESC) AS rank\nFROM `workspace`.`default`.`nmnh_paleo_structured`\nWHERE `country` IS NOT NULL\nGROUP BY `country`\nORDER BY fossil_count DESC",
    "columns": [
      "country",
      "fossil_count",
      "rank"
    ],
    "rows": [
      [
        "United States",
        "443151",
        "1"
      ],
      [
        "Canada",
        "39003",
        "2"
      ],
      [
        "Panama",
        "8607",
        "3"
      ],
      [
        "Dominican Republic",
        "6303",
        "4"
      ],
      [
        "Mexico",
        "3825",
        "5"
      ],
      [
        "Colombia",
        "3580",
        "6"
      ],
      [
        "France",
        "3535",
        "7"
      ],
      [
        "Antarctica",
        "3417",
        "8"
      ],
      [
        "Costa Rica",
        "3277",
        "9"
      ],
      [
        "Pitcairn Island",
        "2715",
        "10"
      ],
      [
        "Kenya",
        "2447",
        "11"
      ],
      [
        "Peru",
        "2075",
        "12"
      ]
    ],
    "suggested_questions": [
      "What are the top 5 countries with the most fossils collected?",
      "How many fossils were collected in South America and Japan?",
      "What is the distribution of fossils collected by continent?"
    ]
  },
  "What are the most common taxonomic names?": {
    "conversation_id": "demo",
    "text": "Some of the most common taxonomic names are:\n- **Plantae** (36,028 occurrences)\n- **Animalia Mollusca Cyrtosoma Gastropoda** (21,371 occurrences)\n- **Animalia Arthropoda Trilobita** (18,906 occurrences)\n- **Animalia Arthropoda Insecta** (18,731 occurrences)\n- **Animalia Arthropoda Ostracoda** (18,276 occurrences)",
    "sql": "SELECT `ft_taxonomic_name`, COUNT(*) AS name_count, RANK() OVER (ORDER BY COUNT(*) DESC) AS rank\nFROM `workspace`.`default`.`nmnh_paleo_structured`\nWHERE `ft_taxonomic_name` IS NOT NULL\nGROUP BY `ft_taxonomic_name`\nORDER BY name_count DESC",
    "columns": [
      "ft_taxonomic_name",
      "name_count",
      "rank"
    ],
    "rows": [
      [
        "Plantae",
        "36028",
        "1"
      ],
      [
        "Animalia Mollusca Cyrtosoma Gastropoda",
        "21371",
        "2"
      ],
      [
        "Animalia Arthropoda Trilobita",
        "18906",
        "3"
      ],
      [
        "Animalia Arthropoda Insecta",
        "18731",
        "4"
      ],
      [
        "Animalia Arthropoda Ostracoda",
        "18276",
        "5"
      ],
      [
        "Animalia Mollusca Conchifera Bivalvia",
        "18271",
        "6"
      ],
      [
        "Animalia Arthropoda Marrellomorpha Marrellida Marrellidae",
        "12279",
        "7"
      ],
      [
        "Animalia Chordata Vertebrata Aves Procellariiformes Procellariidae",
        "9409",
        "8"
      ],
      [
        "Animalia Mollusca Cephalopoda Ammonoidea",
        "8525",
        "9"
      ],
      [
        "Animalia Echinodermata Crinoidea",
        "7201",
        "10"
      ],
      [
        "Animalia Arthropoda Insecta Diptera",
        "6776",
        "11"
      ],
      [
        "Animalia Chordata Vertebrata Pisces Chondrichthyes Elasmobranchii Galeomorphii Carcharhiniformes Carcharhinidae",
        "6770",
        "12"
      ]
    ],
    "suggested_questions": [
      "What are the most common scientific names in the dataset?",
      "What are the most common taxonomic families in the dataset?",
      "What are the most common taxonomic orders in the dataset?"
    ]
  }
};

// The answer to any question the sample doesn't cover.
const DEMO_FALLBACK_REPLY = {
  conversation_id: "demo",
  text: "This is a sample conversation, so only the starter questions have answers. Connect the server to ask anything.",
  sql: null,
  columns: [],
  rows: [],
  suggested_questions: FOSSILS_STARTERS,
};

/** The saved answer to this question, straight away. */
export function demoReplyFor(question) {
  return DEMO_REPLIES[question] ?? DEMO_FALLBACK_REPLY;
}

/** Same shape and behaviour as api.askAgent, but answers from the saved replies. */
export async function askDemoAgent(agentId, question) {
  await new Promise((resolve) => setTimeout(resolve, DEMO_DELAY_MS));
  return demoReplyFor(question);
}
