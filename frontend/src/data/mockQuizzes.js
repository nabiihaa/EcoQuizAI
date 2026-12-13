export const DEFAULT_TOPIC = "Water Conservation";

const GENERIC_PROCEDURAL_TEMPLATES = [
  {
    template: "When examining {topic}, which practice provides the most effective long-term environmental benefit?",
    subtopic: "Solutions & Action",
    options: [
      "Adopting resource conservation and sustainable waste reduction",
      "Maximizing rapid resource consumption without environmental oversight",
      "Relying exclusively on non-renewable energy sources",
      "Delaying ecological protection measures indefinitely"
    ],
    correctAnswer: "Adopting resource conservation and sustainable waste reduction",
    explanation: "Proactive conservation balances resource availability with ecosystem preservation."
  },
  {
    template: "In ecological studies on {topic}, what is a major indicator of environmental degradation?",
    subtopic: "Ecological Impacts",
    options: [
      "Loss of native biodiversity and elevated greenhouse gas concentration",
      "Expansion of protected wildlife reserves and national parks",
      "Increased deployment of solar photovoltaic and wind energy",
      "Widespread adoption of urban rainwater harvesting systems"
    ],
    correctAnswer: "Loss of native biodiversity and elevated greenhouse gas concentration",
    explanation: "Biodiversity loss and high emissions directly reflect environmental stress."
  },
  {
    template: "How does community engagement in {topic} impact public health and climate resilience?",
    subtopic: "Society & Policy",
    options: [
      "It reduces toxic exposures and builds stronger community resilience",
      "It accelerates air pollution in urban neighborhoods",
      "It eliminates public recycling programs entirely",
      "It increases reliance on single-use plastics"
    ],
    correctAnswer: "It reduces toxic exposures and builds stronger community resilience",
    explanation: "Community-driven environmental actions improve local health and mitigate climate risks."
  },
  {
    template: "Which principle is essential for addressing challenges associated with {topic}?",
    subtopic: "Core Principles",
    options: [
      "The Precautionary Principle: taking preventive action when harm is threatened",
      "The Unchecked Consumption Principle: extracting resources until depleted",
      "The Silent Bypass Policy: ignoring environmental impact assessments",
      "The Landfill Expansion Mandate: prioritizing non-recyclable waste disposal"
    ],
    correctAnswer: "The Precautionary Principle: taking preventive action when harm is threatened",
    explanation: "The Precautionary Principle emphasizes taking protective action before scientific certainty when serious harm is threatened."
  },
  {
    template: "What innovative technology or practice directly supports progress in {topic}?",
    subtopic: "Innovation & Technology",
    options: [
      "Implementing circular economy frameworks and clean technologies",
      "Increasing industrial wastewater discharge without treatment",
      "Replacing native forests with synthetic artificial turf",
      "Phasing out energy efficiency standards for industrial manufacturing"
    ],
    correctAnswer: "Implementing circular economy frameworks and clean technologies",
    explanation: "Circular economy frameworks minimize waste and retain material value continuously."
  }
];

export const getMockQuizByTopic = (topicName = "Water Conservation", difficulty = "beginner", count = 5) => {
  const name = topicName.trim() || DEFAULT_TOPIC;

  const questions = [];
  for (let i = 0; i < count; i++) {
    const tmpl = GENERIC_PROCEDURAL_TEMPLATES[i % GENERIC_PROCEDURAL_TEMPLATES.length];
    const qText = tmpl.template.replace("{topic}", name);

    // Shuffle options so correct answer position varies!
    const opts = [...tmpl.options];
    for (let j = opts.length - 1; j > 0; j--) {
      const randIndex = Math.floor(Math.random() * (j + 1));
      [opts[j], opts[randIndex]] = [opts[randIndex], opts[j]];
    }

    questions.push({
      id: i + 1,
      question: qText,
      subtopic: tmpl.subtopic,
      options: opts,
      correctAnswer: tmpl.correctAnswer,
      explanation: tmpl.explanation
    });
  }

  return {
    topic: name,
    difficulty: difficulty,
    questions: questions
  };
};
