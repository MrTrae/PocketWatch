package com.learningessentails.jack_nd_beanstalk_rough;

import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.os.Bundle;
import android.os.SystemClock;
import android.util.Log;
import android.view.View;
import android.widget.Button;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;

import android.media.AudioManager;
import android.media.ToneGenerator;

import androidx.activity.ComponentActivity;

import java.util.ArrayList;
import java.util.Locale;

public class GameActivity extends ComponentActivity
        implements SensorEventListener {

    // ==================================================
    // GAME CONFIGURATION
    // ==================================================

    private static final String TAG = "PocketWatch";

    // ==================================================
    // GAMEPLAY SESSION
    // ==================================================

    private GameSession gameSession;

    private boolean questionAnswered = false;

    private boolean resultsSaved = false;

    // ==================================================
    // GAMEPLAY INTERFACE COMPONENTS
    // ==================================================

    private TextView questionText;

    private Button answerButtonA;
    private Button answerButtonB;
    private Button answerButtonC;
    private Button answerButtonD;

    private Button nextQuestionButton;
    private Button hintButton;

    private TextView climbLevel;
    private ProgressBar climbProgressBar;
    private TextView accuracyText;

    private TextView feedbackText;
    private TextView explanationText;
    private TextView hintText;

    // ==================================================
    // VISUAL BEANSTALK CANVAS
    // ==================================================

    private BeanstalkView beanstalkView;

    // ==================================================
    // SOUND CONFIGURATION
    // ==================================================

    private ToneGenerator toneGenerator;

    // ==================================================
    // ACCELEROMETER CONFIGURATION
    // ==================================================

    private SensorManager sensorManager;
    private Sensor accelerometer;

    private static final float SHAKE_THRESHOLD = 2.7f;

    private static final long SHAKE_COOLDOWN = 1500;

    private long lastShakeTime = 0;

    // ==================================================
    // ACTIVITY INITIALIZATION
    // ==================================================

    @Override
    protected void onCreate(Bundle savedInstanceState) {

        super.onCreate(savedInstanceState);

        setContentView(R.layout.activity_game);

        Log.i(TAG, "GameActivity started");

        // Connect Java to XML components
        initializeViews();

        // Initialize sound feedback
        initializeSound();

        // Initialize hardware sensors
        initializeSensors();

        // Retrieve and validate selected study guide
        if (!initializeGameSession()) {
            return;
        }

        // Connect gameplay button listeners
        initializeListeners();

        // Display initial question
        displayQuestion();

        // Display initial gameplay statistics
        updateGameStats();

    } // End of onCreate()

    // ==================================================
    // INTERFACE INITIALIZATION
    // ==================================================

    private void initializeViews() {

        questionText = findViewById(R.id.questionText);

        answerButtonA = findViewById(R.id.answerButtonA);
        answerButtonB = findViewById(R.id.answerButtonB);
        answerButtonC = findViewById(R.id.answerButtonC);
        answerButtonD = findViewById(R.id.answerButtonD);

        nextQuestionButton =
                findViewById(R.id.nextQuestionButton);

        // Connect gameplay statistics
        climbLevel = findViewById(R.id.climbLevel);

        climbProgressBar =
                findViewById(R.id.climbProgressBar);

        accuracyText = findViewById(R.id.accuracyText);

        // Connect visual beanstalk Canvas
        beanstalkView = findViewById(R.id.beanstalkView);

        // Connect answer feedback
        feedbackText = findViewById(R.id.feedbackText);

        explanationText =
                findViewById(R.id.explanationText);

        // Connect hint components
        hintButton = findViewById(R.id.hintButton);

        hintText = findViewById(R.id.hintText);

        // Connect Return Home button
        Button returnHomeButton =
                findViewById(R.id.returnHomeButton);

        returnHomeButton.setOnClickListener(
                view -> finish()
        );

        // Hide components until needed
        feedbackText.setVisibility(View.GONE);
        explanationText.setVisibility(View.GONE);
        hintText.setVisibility(View.GONE);
        nextQuestionButton.setVisibility(View.GONE);

        Log.i(TAG, "Gameplay interface initialized");

    } // End of initializeViews()

    // ==================================================
    // SOUND INITIALIZATION
    // ==================================================

    private void initializeSound() {

        try {

            toneGenerator = new ToneGenerator(
                    AudioManager.STREAM_MUSIC,
                    70
            );

            Log.i(TAG, "Sound feedback initialized");

        } catch (RuntimeException e) {

            Log.w(TAG, "Sound initialization failed", e);

            toneGenerator = null;
        }

    } // End of initializeSound()

    // ==================================================
    // SENSOR INITIALIZATION
    // ==================================================

    private void initializeSensors() {

        sensorManager = (SensorManager)
                getSystemService(SENSOR_SERVICE);

        if (sensorManager != null) {

            accelerometer =
                    sensorManager.getDefaultSensor(
                            Sensor.TYPE_ACCELEROMETER
                    );
        }

        if (accelerometer != null) {

            Log.i(TAG, "Accelerometer detected");

        } else {

            Log.w(TAG, "Accelerometer unavailable");
        }

    } // End of initializeSensors()

    // ==================================================
    // STUDY GUIDE AND GAME SESSION INITIALIZATION
    // ==================================================

    private boolean initializeGameSession() {

        // Retrieve the previously selected study guide
        SharedPreferences preferences =
                getSharedPreferences(
                        "PocketWatchPrefs",
                        MODE_PRIVATE
                );

        String savedFileName =
                preferences.getString(
                        "lastStudyGuide",
                        ""
                );

        Log.i(TAG, "Selected study guide: " + savedFileName);

        // Prevent gameplay without a selected study guide
        if (savedFileName == null ||
                savedFileName.isEmpty()) {

            Log.w(TAG, "No study guide selected");

            Toast.makeText(
                    this,
                    "Please select a study guide first.",
                    Toast.LENGTH_SHORT
            ).show();

            finish();

            return false;
        }

        // Load questions from selected JSON study guide
        ArrayList<Question> questions =
                QuestionLoader.loadQuestions(
                        this,
                        savedFileName
                );

        Log.i(TAG,
                "GameActivity received " +
                        (questions == null ? 0 : questions.size()) +
                        " questions");

        // Validate question bank
        if (questions == null || questions.isEmpty()) {

            Log.e(TAG, "Question bank is empty");

            Toast.makeText(
                    this,
                    "Unable to load the selected study guide.",
                    Toast.LENGTH_LONG
            ).show();

            finish();

            return false;
        }

        Log.i(TAG, "Question bank validation passed");

        // Initialize gameplay session
        gameSession = new GameSession(questions);

        Log.i(TAG, "GameSession initialized successfully");

        Log.i(TAG,
                "Climb progress: " +
                        gameSession.getClimbProgress());

        Log.i(TAG,
                "Victory level: " +
                        gameSession.getWinLevel());

        Log.i(TAG,
                "Accuracy: " +
                        gameSession.getAccuracy() + "%");

        return true;

    } // End of initializeGameSession()

    // ==================================================
    // BUTTON EVENT HANDLERS
    // ==================================================

    private void initializeListeners() {

        answerButtonA.setOnClickListener(
                view -> handleAnswer(
                        answerButtonA.getText().toString()
                )
        );

        answerButtonB.setOnClickListener(
                view -> handleAnswer(
                        answerButtonB.getText().toString()
                )
        );

        answerButtonC.setOnClickListener(
                view -> handleAnswer(
                        answerButtonC.getText().toString()
                )
        );

        answerButtonD.setOnClickListener(
                view -> handleAnswer(
                        answerButtonD.getText().toString()
                )
        );

        nextQuestionButton.setOnClickListener(
                view -> advanceQuestion()
        );

        hintButton.setOnClickListener(
                view -> displayHint()
        );

        Log.i(TAG, "Gameplay event handlers initialized");

    } // End of initializeListeners()

    // ==================================================
    // UPDATE GAMEPLAY STATISTICS
    // ==================================================

    private void updateGameStats() {

        if (gameSession == null) {
            return;
        }

        int progress = gameSession.getClimbProgress();

        int victoryLevel = gameSession.getWinLevel();

        double accuracy = gameSession.getAccuracy();

        // Update displayed climbing level
        climbLevel.setText(
                "Climb Level: " +
                        progress +
                        "/" +
                        victoryLevel
        );

        // Update visual beanstalk Canvas
        beanstalkView.updateProgress(
                progress,
                victoryLevel
        );

        // Update horizontal progress bar
        climbProgressBar.setMax(victoryLevel);

        climbProgressBar.setProgress(progress);

        // Update displayed accuracy
        accuracyText.setText(
                String.format(
                        Locale.US,
                        "Accuracy: %.1f%%",
                        accuracy
                )
        );

        Log.i(TAG, "Gameplay statistics updated");

    } // End of updateGameStats()

    // ==================================================
    // DISPLAY CURRENT QUESTION
    // ==================================================

    private void displayQuestion() {

        if (gameSession == null ||
                gameSession.isGameWon()) {
            return;
        }

        // Retrieve current question
        Question currentQuestion =
                gameSession.getCurrentQuestion();

        questionText.setText(
                "What is " +
                        currentQuestion.getTerm() +
                        "?"
        );

        // Generate randomized answer choices
        ArrayList<String> choices =
                gameSession.getAnswerChoices();

        // Validate answer choices
        if (choices.size() != 4) {

            Log.e(TAG,
                    "Invalid number of answer choices: " +
                            choices.size());

            Toast.makeText(
                    this,
                    "Invalid answer choices in study guide.",
                    Toast.LENGTH_LONG
            ).show();

            finish();

            return;
        }

        // Display answer choices
        answerButtonA.setText(choices.get(0));
        answerButtonB.setText(choices.get(1));
        answerButtonC.setText(choices.get(2));
        answerButtonD.setText(choices.get(3));

        // Reset question state
        questionAnswered = false;

        // Enable gameplay controls
        setAnswerButtonsEnabled(true);

        hintButton.setEnabled(true);

        // Hide previous question feedback
        feedbackText.setVisibility(View.GONE);

        explanationText.setVisibility(View.GONE);

        hintText.setVisibility(View.GONE);

        nextQuestionButton.setVisibility(View.GONE);

        Log.i(TAG,
                "Displaying question: " +
                        currentQuestion.getTerm());

        Log.i(TAG, "Answer A: " + choices.get(0));
        Log.i(TAG, "Answer B: " + choices.get(1));
        Log.i(TAG, "Answer C: " + choices.get(2));
        Log.i(TAG, "Answer D: " + choices.get(3));

    } // End of displayQuestion()

    // ==================================================
    // PROCESS PLAYER ANSWER
    // ==================================================

    private void handleAnswer(String selectedAnswer) {

        // Prevent duplicate submissions
        if (gameSession == null ||
                questionAnswered ||
                gameSession.isGameWon()) {

            Log.w(TAG, "Answer submission blocked");

            return;
        }

        questionAnswered = true;

        // Submit answer to gameplay engine
        boolean isCorrect =
                gameSession.submitAnswer(selectedAnswer);

        Log.i(TAG,
                "Selected answer: " + selectedAnswer);

        if (isCorrect) {

            Log.i(TAG, "Correct answer!");

        } else {

            Log.i(TAG, "Incorrect answer!");

            Log.i(TAG,
                    "Correct answer: " +
                            gameSession
                                    .getCurrentQuestion()
                                    .getDefinition());
        }

        // Play sound feedback
        playAnswerSound(isCorrect);

        // Refresh gameplay statistics
        updateGameStats();

        // Display answer feedback
        displayAnswerFeedback(isCorrect);

        // Record educational analytics
        logGameStatistics();

        // Prevent additional answer submissions
        setAnswerButtonsEnabled(false);

        hintButton.setEnabled(false);

        // Check victory condition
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
                        gameSession
                                .getCurrentQuestion()
                                .getDefinition()
        );

        feedbackText.setVisibility(View.VISIBLE);

        explanationText.setVisibility(View.VISIBLE);

        Log.i(TAG, "Answer feedback displayed");

    } // End of displayAnswerFeedback()

    // ==================================================
    // ANSWER BUTTON MANAGEMENT
    // ==================================================

    private void setAnswerButtonsEnabled(boolean enabled) {

        answerButtonA.setEnabled(enabled);
        answerButtonB.setEnabled(enabled);
        answerButtonC.setEnabled(enabled);
        answerButtonD.setEnabled(enabled);

    } // End of setAnswerButtonsEnabled()

    // ==================================================
    // AUDIO ANSWER FEEDBACK
    // ==================================================

    private void playAnswerSound(boolean isCorrect) {

        if (toneGenerator == null) {
            return;
        }

        if (isCorrect) {

            toneGenerator.startTone(
                    ToneGenerator.TONE_PROP_ACK,
                    200
            );

        } else {

            toneGenerator.startTone(
                    ToneGenerator.TONE_PROP_NACK,
                    300
            );
        }

    } // End of playAnswerSound()

    // ==================================================
    // HINT MANAGEMENT
    // ==================================================

    private void displayHint() {

        if (gameSession == null ||
                questionAnswered ||
                gameSession.isGameWon()) {

            return;
        }

        // Prevent duplicate hint activation
        if (hintText.getVisibility() == View.VISIBLE) {
            return;
        }

        String hint = gameSession.getHint();

        // Validate available hint
        if (hint == null || hint.trim().isEmpty()) {

            Toast.makeText(
                    this,
                    "No hint available for this question.",
                    Toast.LENGTH_SHORT
            ).show();

            return;
        }

        // Record educational assistance
        gameSession.recordHintUsage();

        // Display hint
        hintText.setText("Hint: " + hint);

        hintText.setVisibility(View.VISIBLE);

        hintButton.setEnabled(false);

        Log.i(TAG, "Hint displayed");

        Log.i(TAG,
                "Hints used: " +
                        gameSession.getHintsUsed());

    } // End of displayHint()

    // ==================================================
    // ADVANCE TO NEXT QUESTION
    // ==================================================

    private void advanceQuestion() {

        if (gameSession == null ||
                !questionAnswered ||
                gameSession.isGameWon()) {

            return;
        }

        // Advance gameplay engine
        gameSession.nextQuestion();

        // Display the next question
        displayQuestion();

        // Refresh gameplay statistics
        updateGameStats();

        Log.i(TAG, "Advanced to next question");

    } // End of advanceQuestion()

    // ==================================================
    // EDUCATIONAL ANALYTICS
    // ==================================================

    private void logGameStatistics() {

        Log.i(TAG,
                "Climb progress: " +
                        gameSession.getClimbProgress());

        Log.i(TAG,
                "Correct answers: " +
                        gameSession.getCorrectAnswers());

        Log.i(TAG,
                "Incorrect answers: " +
                        gameSession.getIncorrectAnswers());

        Log.i(TAG,
                "Total answers: " +
                        gameSession.getTotalAnswers());

        Log.i(TAG,
                "Accuracy: " +
                        gameSession.getAccuracy() + "%");

        Log.i(TAG,
                "Hints used: " +
                        gameSession.getHintsUsed());

        Log.i(TAG,
                "Assisted correct answers: " +
                        gameSession.getAssistedCorrectAnswers());

        Log.i(TAG,
                "Unassisted correct answers: " +
                        gameSession.getUnassistedCorrectAnswers());

        Log.i(TAG,
                "Independent recall rate: " +
                        gameSession.getIndependentRecallRate() +
                        "%");

    } // End of logGameStatistics()

    // ==================================================
    // VICTORY AND RESULTS PERSISTENCE
    // ==================================================

    private void displayVictory() {

        // Save completed session only once
        if (!resultsSaved) {

            ResultsManager.saveResults(
                    this,
                    gameSession
            );

            resultsSaved = true;
        }

        Log.i(TAG, "Victory achieved!");

        Log.i(TAG, gameSession.getSessionSummary());

        // Prevent further gameplay
        setAnswerButtonsEnabled(false);

        nextQuestionButton.setVisibility(View.GONE);

        hintButton.setEnabled(false);

        // Play victory sound
        if (toneGenerator != null) {

            toneGenerator.startTone(
                    ToneGenerator.TONE_PROP_ACK,
                    600
            );
        }

        // Display final session results
        new AlertDialog.Builder(this)

                .setTitle(
                        "Victory! You reached the castle!"
                )

                .setMessage(
                        gameSession.getSessionSummary()
                )

                .setCancelable(false)

                .setPositiveButton(
                        "Return Home",
                        (dialog, which) -> finish()
                )

                .show();

    } // End of displayVictory()

    // ==================================================
    // SENSOR LIFECYCLE MANAGEMENT
    // ==================================================

    @Override
    protected void onResume() {

        super.onResume();

        if (sensorManager != null &&
                accelerometer != null) {

            boolean registered =
                    sensorManager.registerListener(
                            this,
                            accelerometer,
                            SensorManager.SENSOR_DELAY_GAME
                    );

            Log.i(TAG,
                    "Accelerometer listener registered: " +
                            registered);
        }

    } // End of onResume()

    @Override
    protected void onPause() {

        super.onPause();

        if (sensorManager != null) {

            sensorManager.unregisterListener(this);

            Log.i(TAG, "Accelerometer listener unregistered");
        }

        if (toneGenerator != null) {
            toneGenerator.stopTone();
        }

    } // End of onPause()

    // ==================================================
    // ACCELEROMETER EVENT HANDLER
    // ==================================================

    @Override
    public void onSensorChanged(SensorEvent event) {

        // Verify sensor type
        if (event.sensor.getType() !=
                Sensor.TYPE_ACCELEROMETER) {

            return;
        }

        // Prevent sensor activation outside gameplay
        if (gameSession == null ||
                questionAnswered ||
                gameSession.isGameWon()) {

            return;
        }

        // Prevent repeated hints
        if (hintText.getVisibility() == View.VISIBLE) {
            return;
        }

        // Retrieve acceleration values
        float x = event.values[0];
        float y = event.values[1];
        float z = event.values[2];

        // Calculate acceleration relative to gravity
        float acceleration = (float) Math.sqrt(
                x * x +
                        y * y +
                        z * z
        ) / SensorManager.GRAVITY_EARTH;

        long currentTime =
                SystemClock.elapsedRealtime();

        // Detect shake and enforce cooldown
        if (acceleration > SHAKE_THRESHOLD &&
                currentTime - lastShakeTime >
                        SHAKE_COOLDOWN) {

            lastShakeTime = currentTime;

            Log.i(TAG, "Shake detected");

            // Reveal hint through hardware sensor
            displayHint();
        }

    } // End of onSensorChanged()

    @Override
    public void onAccuracyChanged(
            Sensor sensor,
            int accuracy) {

        // Required by SensorEventListener.
        // No additional action needed.

    } // End of onAccuracyChanged()

    // ==================================================
    // RESOURCE CLEANUP
    // ==================================================

    @Override
    protected void onDestroy() {

        if (sensorManager != null) {

            sensorManager.unregisterListener(this);
        }

        if (toneGenerator != null) {

            toneGenerator.release();

            toneGenerator = null;
        }

        super.onDestroy();

        Log.i(TAG, "GameActivity resources released");

    } // End of onDestroy()

} // End of GameActivity class