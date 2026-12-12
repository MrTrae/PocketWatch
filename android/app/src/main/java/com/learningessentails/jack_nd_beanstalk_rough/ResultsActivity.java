package com.learningessentails.jack_nd_beanstalk_rough;

import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.util.Log;

import androidx.activity.ComponentActivity;

import java.text.DateFormat;
import java.util.Date;
import java.util.Locale;

public class ResultsActivity extends ComponentActivity {

    private static final String TAG = "PocketWatch";

    @Override
    protected void onCreate(Bundle savedInstanceState) {

        super.onCreate(savedInstanceState);

        Log.i(TAG, "ResultsActivity started");

        displayResults();

    } // End of onCreate()

    // ==================================================
    // DISPLAY SAVED STUDY SESSION RESULTS
    // ==================================================

    private void displayResults() {

        // Determine whether previous results exist
        if (!ResultsManager.hasResults(this)) {

            new AlertDialog.Builder(this)
                    .setTitle("Study Results")
                    .setMessage("No completed study sessions found.")
                    .setPositiveButton("Return Home",
                            (dialog, which) -> finish())
                    .setCancelable(false)
                    .show();

            return;
        }

        // Retrieve saved results
        SharedPreferences results =
                ResultsManager.loadResults(this);

        // Retrieve session completion date
        long completionTime =
                results.getLong("completionTime", 0);

        String completionDate =
                DateFormat.getDateTimeInstance()
                        .format(new Date(completionTime));

        // Build the results summary
        String summary = String.format(
                Locale.getDefault(),

                "Session Status: Victory\n\n" +
                        "Completed: %s\n\n" +
                        "Climb Level: %d/%d\n" +
                        "Total Answers: %d\n" +
                        "Correct Answers: %d\n" +
                        "Incorrect Answers: %d\n" +
                        "Accuracy: %.1f%%\n\n" +
                        "Hints Used: %d\n" +
                        "Assisted Correct Answers: %d\n" +
                        "Unassisted Correct Answers: %d\n" +
                        "Independent Recall Rate: %.1f%%\n" +
                        "Missed Questions: %d",

                completionDate,
                results.getInt("climbProgress", 0),
                results.getInt("winLevel", 20),
                results.getInt("totalAnswers", 0),
                results.getInt("correctAnswers", 0),
                results.getInt("incorrectAnswers", 0),
                results.getFloat("accuracy", 0),
                results.getInt("hintsUsed", 0),
                results.getInt("assistedCorrectAnswers", 0),
                results.getInt("unassistedCorrectAnswers", 0),
                results.getFloat("independentRecallRate", 0),
                results.getInt("missedQuestions", 0)
        );

        // Present saved results
        new AlertDialog.Builder(this)
                .setTitle("Latest Study Session")
                .setMessage(summary)
                .setPositiveButton("Return Home",
                        (dialog, which) -> finish())
                .setCancelable(false)
                .show();

        Log.i(TAG, "Saved study results displayed");

    } // End of displayResults()

} // End of ResultsActivity class