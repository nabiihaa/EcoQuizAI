export async function validateTopic(topic) {
  if (!topic || typeof topic !== "string" || topic.trim().length < 2) {
    return { is_valid: false, reason: "Topic must be at least 2 characters long." };
  }

  const trimmed = topic.trim();
  const lower = trimmed.toLowerCase();

  // Fast client-side filter for lorem ipsum filler text
  if (lower.includes("lorem") || lower.includes("ipsum")) {
    return {
      is_valid: false,
      reason: "Filler text like 'lorem ipsum' is not allowed. Please enter a genuine environmental topic.",
    };
  }

  try {
    const response = await fetch("/api/quiz/validate-topic", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ topic: trimmed }),
    });

    if (response.ok) {
      return await response.json();
    }

    const errorData = await response.json().catch(() => ({}));
    return {
      is_valid: false,
      reason: errorData.detail || "Unable to validate topic right now. Please check the backend server.",
    };
  } catch (err) {
    console.warn("Could not reach backend topic validator:", err);
    return {
      is_valid: false,
      reason: "Cannot reach backend server to validate topic. Make sure the FastAPI backend is running.",
    };
  }
}

export async function fetchQuiz(
  topic = "Water Conservation",
  difficulty = "beginner",
  questionCount = 5,
  learningGoal = "Sustainability",
  targetAudience = "teens"
) {
  try {
    const response = await fetch("/api/quiz/generate", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        topic: topic,
        difficulty: difficulty,
        question_count: questionCount,
        learning_goal: learningGoal,
        target_audience: targetAudience,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return {
        error: errorData.detail || `Failed to generate AI quiz (HTTP ${response.status}).`,
      };
    }

    const data = await response.json();
    if (data && data.questions && Array.isArray(data.questions) && data.questions.length > 0) {
      return data;
    }

    return {
      error: "The AI returned an empty quiz. Please try generating again.",
    };
  } catch (err) {
    console.error("Could not reach backend API server:", err);
    return {
      error: "Cannot connect to the backend server. Please make sure the FastAPI server is running on port 8000.",
    };
  }
}
