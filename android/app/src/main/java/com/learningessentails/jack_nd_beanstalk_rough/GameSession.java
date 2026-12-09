package com.learningessentails.jack_nd_beanstalk_rough;

import java.util.ArrayList;
import java.util.Collections;

public class GameSession {

    // Game configuration
    private static final int WIN_LEVEL = 20;

    // Player statistics
    private int climbProgress = 0;
    private int correctAnswers = 0;
    private int incorrectAnswers = 0;
    private int totalAnswers = 0;

    // Question management
    private int currentQuestionIndex = 0;
    private final ArrayList<Question> questions;
    private final ArrayList<Question> missedQuestions;

    // Constructor
    public GameSession(ArrayList<Question> questions) {

        if (questions == null || questions.isEmpty()) {
            throw new IllegalArgumentException(
                    "Study guide contains no questions");
        }

        this.questions = new ArrayList<>(questions);
        this.missedQuestions = new ArrayList<>();

        // Randomize question order
        Collections.shuffle(this.questions);
    }

    // Retrieve the current question
    public Question getCurrentQuestion() {

        return questions.get(currentQuestionIndex);
    }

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
    }

    // Process the player's answer
    public boolean submitAnswer(String selectedAnswer) {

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

        } else {

            incorrectAnswers++;

            climbProgress = Math.max(0, climbProgress - 1);

            missedQuestions.add(currentQuestion);
        }

        return isCorrect;

    } // End of submitAnswer()

    // Advance to the next question
    public void nextQuestion() {

        if (isGameWon()) {
            return;
        }

        currentQuestionIndex++;

        // Restart the question bank if exhausted
        if (currentQuestionIndex >= questions.size()) {

            Collections.shuffle(questions);

            currentQuestionIndex = 0;
        }
    }

    // Calculate player accuracy
    public double getAccuracy() {

        if (totalAnswers == 0) {
            return 0.0;
        }

        return (correctAnswers * 100.0) / totalAnswers;
    }

    // Check victory condition
    public boolean isGameWon() {

        return climbProgress >= WIN_LEVEL;
    }

    // Retrieve the current question's hint
    public String getHint() {

        return getCurrentQuestion().getHint();
    }

    // Getter methods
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

    public ArrayList<Question> getMissedQuestions() {
        return new ArrayList<>(missedQuestions);
    }

} // End of GameSession class