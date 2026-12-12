package com.learningessentails.jack_nd_beanstalk_rough;

import java.util.ArrayList;
import java.util.Collections;


public class GameSession {

    // ==================================================
    // GAME CONFIGURATION
    // ==================================================

    private static final int WIN_LEVEL = 20;


    // ==================================================
    // PLAYER STATISTICS
    // ==================================================

    private int climbProgress = 0;
    private int correctAnswers = 0;
    private int incorrectAnswers = 0;
    private int totalAnswers = 0;


    // ==================================================
    // HINT USAGE ANALYTICS
    // ==================================================

    private int hintsUsed = 0;
    private int assistedCorrectAnswers = 0;
    private int unassistedCorrectAnswers = 0;

    private boolean hintUsedForCurrentQuestion = false;


    // ==================================================
    // QUESTION MANAGEMENT
    // ==================================================

    private int currentQuestionIndex = 0;

    private final ArrayList<Question> questions;
    private final ArrayList<Question> missedQuestions;


    // ==================================================
    // CONSTRUCTOR
    // ==================================================

    public GameSession(ArrayList<Question> questions) {

        // Prevent gameplay with an invalid question bank
        if (questions == null || questions.isEmpty()) {

            throw new IllegalArgumentException(
                    "Study guide contains no questions");
        }

        this.questions = new ArrayList<>(questions);
        this.missedQuestions = new ArrayList<>();

        // Randomize question order
        Collections.shuffle(this.questions);

    } // End of constructor


    // ==================================================
    // QUESTION RETRIEVAL
    // ==================================================

    public Question getCurrentQuestion() {

        return questions.get(currentQuestionIndex);

    } // End of getCurrentQuestion()


    // Generate randomized answer choices
    public ArrayList<String> getAnswerChoices() {

        Question currentQuestion = getCurrentQuestion();

        ArrayList<String> choices = new ArrayList<>();

        // Add the correct answer
        choices.add(currentQuestion.getDefinition());

        // Add incorrect answers
        choices.addAll(currentQuestion.getDistractors());

        // Randomize answer positions
        Collections.shuffle(choices);

        return choices;

    } // End of getAnswerChoices()


    // ==================================================
    // ANSWER PROCESSING
    // ==================================================

    public boolean submitAnswer(String selectedAnswer) {

        // Prevent additional submissions after victory
        if (isGameWon()) {
            return false;
        }

        Question currentQuestion = getCurrentQuestion();

        boolean isCorrect = currentQuestion
                .getDefinition().equals(selectedAnswer);

        totalAnswers++;

        if (isCorrect) {

            correctAnswers++;
            climbProgress++;

            // Determine whether assistance was used
            if (hintUsedForCurrentQuestion) {

                assistedCorrectAnswers++;

            } else {

                unassistedCorrectAnswers++;
            }

        } else {

            incorrectAnswers++;

            // Prevent climb progress from falling below zero
            climbProgress = Math.max(0, climbProgress - 1);

            // Store missed questions for future review
            missedQuestions.add(currentQuestion);
        }

        return isCorrect;

    } // End of submitAnswer()


    // ==================================================
    // QUESTION NAVIGATION
    // ==================================================

    public void nextQuestion() {

        // Prevent advancement after victory
        if (isGameWon()) {
            return;
        }

        currentQuestionIndex++;

        // Reset hint tracking for the next question
        hintUsedForCurrentQuestion = false;

        // Restart the question bank if exhausted
        if (currentQuestionIndex >= questions.size()) {

            Collections.shuffle(questions);

            currentQuestionIndex = 0;
        }

    } // End of nextQuestion()


    // ==================================================
    // HINT MANAGEMENT
    // ==================================================

    // Retrieve the current question's hint
    public String getHint() {

        return getCurrentQuestion().getHint();

    } // End of getHint()


    // Record hint usage once per question attempt
    public void recordHintUsage() {

        if (!hintUsedForCurrentQuestion && !isGameWon()) {

            String hint = getHint();

            // Do not count unavailable or empty hints
            if (hint == null || hint.trim().isEmpty()) {
                return;
            }

            hintsUsed++;

            hintUsedForCurrentQuestion = true;
        }

    } // End of recordHintUsage()


    // Determine whether assistance has already been used
    public boolean hasUsedHintForCurrentQuestion() {

        return hintUsedForCurrentQuestion;
    }


    // ==================================================
    // EDUCATIONAL PERFORMANCE ANALYTICS
    // ==================================================

    // Calculate overall accuracy
    public double getAccuracy() {

        if (totalAnswers == 0) {
            return 0.0;
        }

        return (correctAnswers * 100.0) / totalAnswers;

    } // End of getAccuracy()


    // Calculate independent recall performance
    public double getIndependentRecallRate() {

        if (totalAnswers == 0) {
            return 0.0;
        }

        return (unassistedCorrectAnswers * 100.0)
                / totalAnswers;

    } // End of getIndependentRecallRate()


    // Calculate percentage of correct answers using hints
    public double getAssistedCorrectRate() {

        if (correctAnswers == 0) {
            return 0.0;
        }

        return (assistedCorrectAnswers * 100.0)
                / correctAnswers;

    } // End of getAssistedCorrectRate()


    // ==================================================
    // VICTORY MANAGEMENT
    // ==================================================

    public boolean isGameWon() {

        return climbProgress >= WIN_LEVEL;

    } // End of isGameWon()


    // Calculate percentage of climb completed
    public double getCompletionPercentage() {

        return (climbProgress * 100.0) / WIN_LEVEL;
    }


    // Calculate remaining climb levels
    public int getRemainingLevels() {

        return Math.max(0, WIN_LEVEL - climbProgress);
    }


    // ==================================================
    // GAMEPLAY STATISTICS GETTERS
    // ==================================================

    public int getClimbProgress() {
        return climbProgress;
    }

    public int getWinLevel() {
        return WIN_LEVEL;
    }

    public int getCorrectAnswers() {
        return correctAnswers;
    }

    public int getIncorrectAnswers() {
        return incorrectAnswers;
    }

    public int getTotalAnswers() {
        return totalAnswers;
    }

    public int getQuestionBankSize() {
        return questions.size();
    }


    // ==================================================
    // HINT ANALYTICS GETTERS
    // ==================================================

    public int getHintsUsed() {
        return hintsUsed;
    }

    public int getAssistedCorrectAnswers() {
        return assistedCorrectAnswers;
    }

    public int getUnassistedCorrectAnswers() {
        return unassistedCorrectAnswers;
    }


    // ==================================================
    // MISSED QUESTION MANAGEMENT
    // ==================================================

    public ArrayList<Question> getMissedQuestions() {

        return new ArrayList<>(missedQuestions);
    }

    public int getMissedQuestionCount() {

        return missedQuestions.size();
    }


    // ==================================================
    // SESSION RESULTS
    // ==================================================

    public String getSessionSummary() {

        return String.format(
                java.util.Locale.US,

                "Session Status: %s\n" +
                        "Climb Level: %d/%d\n" +
                        "Total Answers: %d\n" +
                        "Correct Answers: %d\n" +
                        "Incorrect Answers: %d\n" +
                        "Accuracy: %.1f%%\n" +
                        "Hints Used: %d\n" +
                        "Assisted Correct Answers: %d\n" +
                        "Unassisted Correct Answers: %d\n" +
                        "Independent Recall Rate: %.1f%%\n" +
                        "Missed Questions: %d",

                isGameWon() ? "Victory" : "Incomplete",
                climbProgress,
                WIN_LEVEL,
                totalAnswers,
                correctAnswers,
                incorrectAnswers,
                getAccuracy(),
                hintsUsed,
                assistedCorrectAnswers,
                unassistedCorrectAnswers,
                getIndependentRecallRate(),
                getMissedQuestionCount()
        );

    } // End of getSessionSummary()


} // End of GameSession class