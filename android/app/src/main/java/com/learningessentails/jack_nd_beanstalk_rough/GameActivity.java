package com.learningessentails.jack_nd_beanstalk_rough;

import android.os.Bundle;
import android.util.Log;
import android.content.SharedPreferences;
import android.widget.Toast;
import android.widget.TextView;
import android.widget.Button;
import android.widget.ProgressBar;
import java.util.Locale;
import java.util.ArrayList;
import androidx.activity.ComponentActivity;
import android.view.View;
import android.graphics.Color;
import android.app.AlertDialog;


public class GameActivity extends ComponentActivity {

    // Active gameplay session
    private GameSession gameSession;

    // Track whether the current question has been answered
    private boolean questionAnswered = false;

    // Gameplay interface components
    private TextView questionText;

    private Button answerButtonA;
    private Button answerButtonB;
    private Button answerButtonC;
    private Button answerButtonD;
    private Button nextQuestionButton;
    // Gameplay statistics components
    private TextView climbLevel;
    private ProgressBar climbProgressBar;
    private TextView accuracyText;

    // Hint interface components
    private Button hintButton;
    private TextView hintText;



    // ==================================================
    // ACTIVITY INITIALIZATION
    // ==================================================

    private TextView feedbackText;
    private TextView explanationText;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_game);

        Log.i("PocketWatch", "GameActivity started");

        // Connect gameplay interface components
        questionText = findViewById(R.id.questionText);

        answerButtonA = findViewById(R.id.answerButtonA);
        answerButtonB = findViewById(R.id.answerButtonB);
        answerButtonC = findViewById(R.id.answerButtonC);
        answerButtonD = findViewById(R.id.answerButtonD);
// Connect next question button listener
        nextQuestionButton = findViewById(R.id.nextQuestionButton);

        nextQuestionButton.setOnClickListener(v ->
                advanceQuestion());

        // Connect gameplay statistics components
        climbLevel = findViewById(R.id.climbLevel);
        climbProgressBar = findViewById(R.id.climbProgressBar);
        accuracyText = findViewById(R.id.accuracyText);


        // Connect answer feedback components
        feedbackText = findViewById(R.id.feedbackText);
        explanationText = findViewById(R.id.explanationText);

        // Connect hint interface components
        hintButton = findViewById(R.id.hintButton);
        hintText = findViewById(R.id.hintText);

        // Connect hint button listener
        hintButton.setOnClickListener(v ->
                displayHint());

        // Connect Return Home button
        Button returnHomeButton = findViewById(R.id.returnHomeButton);

        // Return to the main menu
        returnHomeButton.setOnClickListener(v -> finish());


        // Retrieve the previously selected study guide
        SharedPreferences preferences =
                getSharedPreferences("PocketWatchPrefs", MODE_PRIVATE);

        String savedFileName =
                preferences.getString("lastStudyGuide", "");

        Log.i("PocketWatch",
                "Selected study guide: " + savedFileName);


        // Prevent gameplay without a selected study guide
        if (savedFileName.isEmpty()) {

            Log.w("PocketWatch", "No study guide selected");

            Toast.makeText(
                    this,
                    "Please select a study guide first.",
                    Toast.LENGTH_SHORT
            ).show();

            finish();
            return;
        }


        // Load questions from the selected study guide
        ArrayList<Question> questions =
                QuestionLoader.loadQuestions(this, savedFileName);

        Log.i("PocketWatch",
                "GameActivity received " + questions.size() + " questions");


        // Validate the question bank
        if (questions.isEmpty()) {

            Log.e("PocketWatch",
                    "Question bank is empty: " + savedFileName);

            Toast.makeText(
                    this,
                    "Unable to load questions from the selected study guide.",
                    Toast.LENGTH_LONG
            ).show();

            finish();
            return;
        }

        Log.i("PocketWatch", "Question bank validation passed");


        // Initialize the gameplay session
        gameSession = new GameSession(questions);

        Log.i("PocketWatch", "GameSession initialized successfully");


        // Verify initial gameplay statistics
        Log.i("PocketWatch",
                "Climb progress: " + gameSession.getClimbProgress());

        Log.i("PocketWatch",
                "Victory level: " + gameSession.getWinLevel());

        Log.i("PocketWatch",
                "Accuracy: " + gameSession.getAccuracy() + "%");

        Log.i("PocketWatch",
                "Current question: " +
                        gameSession.getCurrentQuestion().getTerm());


        // Connect answer button listeners
        answerButtonA.setOnClickListener(v ->
                handleAnswer(answerButtonA.getText().toString()));

        answerButtonB.setOnClickListener(v ->
                handleAnswer(answerButtonB.getText().toString()));

        answerButtonC.setOnClickListener(v ->
                handleAnswer(answerButtonC.getText().toString()));

        answerButtonD.setOnClickListener(v ->
                handleAnswer(answerButtonD.getText().toString()));


        // Display the first gameplay question
        displayQuestion();

        // Display initial gameplay statistics
        updateGameStats();



    } // End of onCreate()
// ==================================================
// GAMEPLAY STATISTICS
// ==================================================

    private void updateGameStats() {

        // Retrieve current gameplay statistics
        int progress = gameSession.getClimbProgress();
        int victoryLevel = gameSession.getWinLevel();
        double accuracy = gameSession.getAccuracy();

        // Update the displayed climb level
        climbLevel.setText(
                "Climb Level: " + progress + "/" + victoryLevel
        );

        // Update the progress bar
        climbProgressBar.setMax(victoryLevel);
        climbProgressBar.setProgress(progress);

        // Update the displayed accuracy
        accuracyText.setText(
                String.format(Locale.US, "Accuracy: %.1f%%", accuracy)
        );

        Log.i("PocketWatch", "Gameplay statistics updated");

    } // End of updateGameStats()

    // ==================================================
    // QUESTION AND ANSWER DISPLAY
    // ==================================================

    private void displayQuestion() {

        // Retrieve the current question
        Question currentQuestion =
                gameSession.getCurrentQuestion();

        // Display the vocabulary term
        questionText.setText(
                "What is " + currentQuestion.getTerm() + "?"
        );

        // Retrieve randomized answer choices
        ArrayList<String> choices =
                gameSession.getAnswerChoices();


        // Validate the number of answer choices
        if (choices.size() != 4) {

            Log.e("PocketWatch",
                    "Invalid number of answer choices: " + choices.size());

            Toast.makeText(
                    this,
                    "Invalid answer choices in study guide.",
                    Toast.LENGTH_LONG
            ).show();

            finish();
            return;
        }


        // Populate the answer buttons
        answerButtonA.setText(choices.get(0));
        answerButtonB.setText(choices.get(1));
        answerButtonC.setText(choices.get(2));
        answerButtonD.setText(choices.get(3));


        // Verify question and answer choices through Logcat
        Log.i("PocketWatch",
                "Displaying question: " + currentQuestion.getTerm());

        Log.i("PocketWatch", "Answer A: " + choices.get(0));
        Log.i("PocketWatch", "Answer B: " + choices.get(1));
        Log.i("PocketWatch", "Answer C: " + choices.get(2));
        Log.i("PocketWatch", "Answer D: " + choices.get(3));

    } // End of displayQuestion()


    // ==================================================
    // ANSWER PROCESSING
    // ==================================================

    private void handleAnswer(String selectedAnswer) {

        // Prevent duplicate submissions
        if (questionAnswered || gameSession.isGameWon()) {

            Log.w("PocketWatch", "Answer submission blocked");

            return;
        }

        // Mark the current question as answered
        questionAnswered = true;

        // Submit the answer to the gameplay engine
        boolean isCorrect =
                gameSession.submitAnswer(selectedAnswer);

        // Verify the selected answer
        Log.i("PocketWatch",
                "Selected answer: " + selectedAnswer);

        // Determine whether the answer was correct
        if (isCorrect) {
            Log.i("PocketWatch", "Correct answer!");

        } else {

            Log.i("PocketWatch", "Incorrect answer!");
            Log.i("PocketWatch",
                    "Correct answer: " +
                            gameSession.getCurrentQuestion().getDefinition());


        }

            // Verify educational analytics
            Log.i("PocketWatch",
                    "Hints used: " + gameSession.getHintsUsed());

            Log.i("PocketWatch",
                    "Assisted correct answers: " +
                            gameSession.getAssistedCorrectAnswers());

            Log.i("PocketWatch",
                    "Unassisted correct answers: " +
                            gameSession.getUnassistedCorrectAnswers());

            Log.i("PocketWatch",
                    "Independent recall rate: " +
                            gameSession.getIndependentRecallRate() + "%");

            // Refresh gameplay statistics
            updateGameStats();




        // Verify updated gameplay statistics
        Log.i("PocketWatch",
                "Climb progress: " + gameSession.getClimbProgress());

        Log.i("PocketWatch",
                "Correct answers: " + gameSession.getCorrectAnswers());

        Log.i("PocketWatch",
                "Incorrect answers: " + gameSession.getIncorrectAnswers());

        Log.i("PocketWatch",
                "Total answers: " + gameSession.getTotalAnswers());

        Log.i("PocketWatch",
                "Accuracy: " + gameSession.getAccuracy() + "%");
// Refresh gameplay statistics
        updateGameStats();

// Display visual answer feedback
        displayAnswerFeedback(isCorrect);

// Disable answer buttons after submission
        answerButtonA.setEnabled(false);
        answerButtonB.setEnabled(false);
        answerButtonC.setEnabled(false);
        answerButtonD.setEnabled(false);

        // Determine whether the player has achieved victory
        if (gameSession.isGameWon()) {

            displayVictory();

        } else {

            nextQuestionButton.setVisibility(View.VISIBLE);

        }

    } // End of handleAnswer()

// ==================================================
// VISUAL ANSWER FEEDBACK
// ==================================================

    private void displayAnswerFeedback(boolean isCorrect) {

        if (isCorrect) {

            feedbackText.setText("Correct!");
            feedbackText.setTextColor(Color.GREEN);

        } else {

            feedbackText.setText("Incorrect!");
            feedbackText.setTextColor(Color.RED);
        }

        // Display the correct definition
        explanationText.setText(
                "Correct Answer:\n" +
                        gameSession.getCurrentQuestion().getDefinition()
        );

        // Reveal feedback components
        feedbackText.setVisibility(View.VISIBLE);
        explanationText.setVisibility(View.VISIBLE);

        Log.i("PocketWatch", "Answer feedback displayed");

    } // End of displayAnswerFeedback()

    // ==================================================
// QUESTION NAVIGATION
// ==================================================

    private void advanceQuestion() {

        // Prevent advancement before answering or after victory
        if (!questionAnswered || gameSession.isGameWon()) {
            return;
        }

        // Hide previous answer feedback
        feedbackText.setVisibility(View.GONE);
        explanationText.setVisibility(View.GONE);

        // Reset previous question's hint
        hintText.setVisibility(View.GONE);
        hintText.setText("");

        // Retrieve the next question
        gameSession.nextQuestion();

        // Reset the question submission state
        questionAnswered = false;

        // Re-enable answer buttons
        answerButtonA.setEnabled(true);
        answerButtonB.setEnabled(true);
        answerButtonC.setEnabled(true);
        answerButtonD.setEnabled(true);

        // Hide previous answer feedback
        feedbackText.setVisibility(View.GONE);
        explanationText.setVisibility(View.GONE);

        // Hide the next question button
        nextQuestionButton.setVisibility(View.GONE);

        // Display the new question
        displayQuestion();

        Log.i("PocketWatch", "Advanced to next question");

    } // End of advanceQuestion()

    // ==================================================
// HINT SYSTEM
// ==================================================

    private void displayHint() {

        // Prevent hints after answering or reaching victory
        if (questionAnswered || gameSession.isGameWon()) {
            return;
        }

        // Retrieve the current question's hint
        String hint = gameSession.getHint();

        // Verify that a hint is available
        if (hint == null || hint.trim().isEmpty()) {

            hintText.setText("No hint available.");
            hintText.setVisibility(View.VISIBLE);
            return;
        }

        // Record hint usage in the gameplay engine
        gameSession.recordHintUsage();

        // Display the hint
        hintText.setText(hint);
        hintText.setVisibility(View.VISIBLE);

        // Verify hint analytics
        Log.i("PocketWatch", "Hint displayed");

        Log.i("PocketWatch",
                "Total hints used: " + gameSession.getHintsUsed());

    } // End of displayHint()


// ==================================================
// VICTORY MANAGEMENT
// ==================================================

    private void displayVictory() {

        // Save completed study session results
        ResultsManager.saveResults(this, gameSession);

        Log.i("PocketWatch", "Victory achieved!");

        Log.i("PocketWatch", gameSession.getSessionSummary());

        // Prevent further gameplay
        nextQuestionButton.setVisibility(View.GONE);
        hintButton.setEnabled(false);

        // Display final session results
        new AlertDialog.Builder(this)
                .setTitle("Victory! You reached the castle!")
                .setMessage(gameSession.getSessionSummary())
                .setCancelable(false)
                .setPositiveButton("Return Home", (dialog, which) -> {
                    finish();
                })
                .show();

    } // End of displayVictory()



} // End of GameActivity class