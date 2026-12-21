import process from "node:process";
import { expect, test } from "@playwright/test";

const generatePath = "/api/quiz/generate";
const savePath = "/api/history/save";
const password = "EcoQuizTest!123";
const learnerName = "Sam Rivera";

function apiResponse(page, path) {
  return page.waitForResponse((response) =>
    new URL(response.url()).pathname === path && response.request().method() === "POST"
  );
}

async function capture(page, testInfo, name, options = {}) {
  if (process.env.ECOQUIZ_CAPTURE_UI === "1") {
    await page.screenshot({
      path: testInfo.outputPath(`${name}.png`),
      animations: "disabled",
      ...options,
    });
  }
}

async function answerQuiz(page, questions, missedIndex = -1) {
  for (const [index, question] of questions.entries()) {
    await expect(page.getByText(`Question ${index + 1} of ${questions.length}`, { exact: true })).toBeVisible();
    await expect(page.getByRole("heading", { name: question.question, exact: true })).toBeVisible();
    const next = page.getByRole("button", { name: /^(Next|Submit Quiz)/ });
    await expect(next).toBeDisabled();
    const answer = index === missedIndex
      ? question.options.find((option) => option !== question.correctAnswer)
      : question.correctAnswer;
    await page.getByRole("button").filter({ hasText: answer }).click();
    await expect(next).toBeEnabled();

    if (index === 1) {
      await page.getByRole("button", { name: /Previous/ }).click();
      await expect(page.getByText(`Question 1 of ${questions.length}`, { exact: true })).toBeVisible();
      await expect(next).toBeEnabled();
      await next.click();
      await expect(page.getByText(`Question 2 of ${questions.length}`, { exact: true })).toBeVisible();
      await expect(next).toBeEnabled();
    }
    await next.click();
  }
}

test("a learner signs up, reviews a missed answer, and sees saved history after login", async ({ page }, testInfo) => {
  const email = `sam.${testInfo.parallelIndex}.${testInfo.repeatEachIndex}.${testInfo.retry}@example.com`;
  await page.goto("/");
  await page.getByRole("button", { name: "Sign Up", exact: true }).click();
  await page.getByLabel("Full Name").fill(learnerName);
  await page.getByLabel("Email", { exact: true }).fill(email);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByLabel("Confirm Password").fill("DifferentTest!123");
  await page.getByRole("button", { name: /^Create Account/ }).click();
  await expect(page.getByText(/Passwords do not match/)).toBeVisible();

  await page.getByLabel("Confirm Password").fill(password);
  await page.getByRole("button", { name: /^Create Account/ }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
  await expect(page.getByRole("heading", { name: `Welcome back, ${learnerName}!` })).toBeVisible();
  await expect(page.getByText("You haven't taken any quizzes yet!")).toBeVisible();

  await page.getByRole("button", { name: "Create Quiz", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Customize Your Quiz" })).toBeVisible();
  await capture(page, testInfo, "create-quiz", { fullPage: true });
  const generated = apiResponse(page, generatePath);
  await page.getByRole("button", { name: /Generate Custom Quiz/ }).click();
  const quizResponse = await generated;
  expect(quizResponse.status()).toBe(200);
  const quiz = await quizResponse.json();
  expect(quiz.topic).toBe("Water Conservation");
  expect(quiz.questions).toHaveLength(5);
  await expect(page.getByText("Question 1 of 5", { exact: true })).toBeVisible();
  await capture(page, testInfo, "quiz");

  const saved = apiResponse(page, savePath);
  await answerQuiz(page, quiz.questions, 0);
  await expect(page.getByText("80% Score", { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Review Correct Answers (1 missed)" })).toBeVisible();
  await expect(page.getByText(quiz.questions[0].correctAnswer, { exact: true })).toBeVisible();
  await expect(page.getByText(quiz.questions[0].explanation, { exact: false })).toBeVisible();
  const saveResponse = await saved;
  expect(saveResponse.status()).toBe(201);
  expect(saveResponse.request().postDataJSON()).toEqual({
    topic: "Water Conservation", score: 4, total: 5, percentage: 80,
  });
  await capture(page, testInfo, "results", { fullPage: true });

  await page.getByRole("button", { name: /View Dashboard/ }).click();
  const history = page.locator(".history-card");
  await expect(history).toHaveCount(1);
  await expect(history.first()).toContainText("Water Conservation");
  await expect(history.first()).toContainText("4 / 5 (80%)");
  await expect(page.locator(".badge-card.unlocked")).toContainText("Water Guardian");
  await expect(page.getByText("Complete a quiz on another topic to see this insight")).toBeVisible();
  await capture(page, testInfo, "dashboard", { fullPage: true });

  await page.getByRole("button", { name: "Log Out" }).click();
  await expect(page).toHaveURL("/");
  await page.goto("/dashboard");
  await expect(page).toHaveURL(/\/login$/);
  await page.getByLabel("Email", { exact: true }).fill(email);
  await page.getByLabel("Password", { exact: true }).fill("WrongPassword!123");
  await page.getByRole("button", { name: /^Log In/ }).click();
  await expect(page.getByText(/Invalid email or password/)).toBeVisible();
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: /^Log In/ }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
  await expect(history).toHaveCount(1);
  await expect(history.first()).toContainText("4 / 5 (80%)");
});

test("a guest completes an Ocean Pollution surprise quiz without saving history", async ({ page }, testInfo) => {
  const saveRequests = [];
  page.on("request", (request) => {
    if (new URL(request.url()).pathname === savePath) saveRequests.push(request);
  });

  await page.goto("/");
  await expect(page.getByRole("heading", { name: /Learn about the planet/ })).toBeVisible();
  await capture(page, testInfo, "landing");
  await page.getByRole("button", { name: /Take Quiz Without Signing Up/ }).click();
  await expect(page).toHaveURL(/\/random$/);
  await page.evaluate(() => {
    // Select the Ocean Pollution entry to exercise the built-in topic without Groq.
    Math.random = () => 0.31;
  });
  await page.getByRole("button", { name: "Generate Random Topic" }).click();
  await expect(page.getByRole("heading", { name: "Ocean Pollution" })).toBeVisible();
  const generated = apiResponse(page, generatePath);
  await page.getByRole("button", { name: /Start Quiz/ }).click();
  const quizResponse = await generated;
  expect(quizResponse.status()).toBe(200);
  const quiz = await quizResponse.json();
  expect(quiz.topic).toBe("Ocean Pollution");
  expect(quiz.questions).toHaveLength(5);
  await answerQuiz(page, quiz.questions);

  await expect(page.getByText("100% Score", { exact: true })).toBeVisible();
  await expect(page.getByRole("button", { name: "Create Free Account" })).toBeVisible();
  await expect(page.getByRole("button", { name: /View Dashboard/ })).toHaveCount(0);
  await page.getByRole("button", { name: "Take Another Quiz" }).click();
  await expect(page).toHaveURL(/\/random$/);
  expect(saveRequests).toHaveLength(0);
});

test("the topic catalog filters results and starts a matching quiz", async ({ page }) => {
  await page.goto("/topics");
  const search = page.getByPlaceholder("Search topics, tags, or concepts...");
  await page.getByRole("button", { name: "Solutions & Energy", exact: true }).click();
  await search.fill("coral");
  await expect(page.getByText("No environmental topics match your search query.")).toBeVisible();
  await page.getByRole("button", { name: "Clear Filters" }).click();
  await expect(search).toHaveValue("");
  await search.fill("pollinators");
  await expect(page.getByRole("heading", { name: "Biodiversity", exact: true })).toBeVisible();
  await expect(page.getByRole("button", { name: /Start Quiz/ })).toHaveCount(1);
  const generated = apiResponse(page, generatePath);
  await page.getByRole("button", { name: /Start Quiz/ }).click();
  const response = await generated;
  expect(response.status()).toBe(200);
  expect(await response.json()).toMatchObject({ topic: "Biodiversity", difficulty: "intermediate" });
  await expect(page.getByText("Question 1 of 5", { exact: true })).toBeVisible();
});

test("custom validation rejects gibberish and passes the selected quiz settings", async ({ page }) => {
  await page.goto("/create");
  const topicInput = page.getByPlaceholder("Or type custom environmental topic...");
  const generate = page.getByRole("button", { name: /Generate Custom Quiz/ });
  await topicInput.fill("asdfghjkl");
  const invalid = apiResponse(page, "/api/quiz/validate-topic");
  await generate.click();
  const invalidResponse = await (await invalid).json();
  expect(invalidResponse).toMatchObject({ is_valid: false });
  expect(invalidResponse.reason).toMatch(/random keystrokes/);
  await expect(page.getByText(invalidResponse.reason, { exact: true })).toBeVisible();
  await expect(page).toHaveURL(/\/create$/);

  await topicInput.fill("Climate Change");
  await page.getByRole("button", { name: /Kids \(8–12\)/ }).click();
  await page.getByRole("button", { name: /Intermediate/ }).click();
  await page.getByRole("button", { name: "10 Questions", exact: true }).click();
  const validation = apiResponse(page, "/api/quiz/validate-topic");
  const generated = apiResponse(page, generatePath);
  await generate.click();
  expect(await (await validation).json()).toMatchObject({ is_valid: true });
  const response = await generated;
  expect(response.status()).toBe(200);
  expect(response.request().postDataJSON()).toEqual({
    topic: "Climate Change",
    difficulty: "intermediate",
    question_count: 10,
    learning_goal: "Sustainability",
    target_audience: "kids",
  });
  const quiz = await response.json();
  expect(quiz.questions).toHaveLength(10);
  await expect(page.getByText("Question 1 of 10", { exact: true })).toBeVisible();
});

test("a generation error is visible and a new request can succeed", async ({ page }) => {
  await page.route(`**${generatePath}`, (route) => route.fulfill({
    status: 503,
    json: { detail: "The AI service is temporarily unavailable." },
  }), { times: 1 });

  await page.goto("/create");
  await page.getByRole("button", { name: /Generate Custom Quiz/ }).click();
  await expect(page.getByRole("heading", { name: "Unable to Generate Quiz" })).toBeVisible();
  await expect(page.getByText("The AI service is temporarily unavailable.")).toBeVisible();
  await page.getByRole("button", { name: /Back to Customize Quiz/ }).click();
  await expect(page).toHaveURL(/\/create$/);
  await page.getByRole("button", { name: /Generate Custom Quiz/ }).click();
  await expect(page.getByText("Question 1 of 5", { exact: true })).toBeVisible();
});
