package com.learningessentails.jack_nd_beanstalk_rough;

import android.content.Context;
import android.content.SharedPreferences;
import android.util.Log;

public class ResultsManager {

    // Storage configuration
    private static final String PREFS_NAME = "PocketWatchResults";
    private static final String TAG = "PocketWatch";

    // ==================================================
    // SAVE COMPLETED STUDY SESSION
    // ==================================================

    public static void saveResults(Context context,
                                   GameSession gameSession) {

        // Only save completed sessions
        if (!gameSession.isGameWon()) {
            Log.w(TAG, "Incomplete session was not saved");
            return;
        }

        SharedPreferences preferences =
                context.getSharedPreferences(
                        PREFS_NAME, Context.MODE_PRIVATE);

        SharedPreferences.Editor editor = preferences.edit();

        // Save session status
        editor.putBoolean("hasResults", true);

        // Save gameplay statistics
        editor.putInt("climbProgress",
                gameSession.getClimbProgress());

        editor.putInt("winLevel",
                gameSession.getWinLevel());

        editor.putInt("totalAnswers",
                gameSession.getTotalAnswers());

        editor.putInt("correctAnswers",
                gameSession.getCorrectAnswers());

        editor.putInt("incorrectAnswers",
                gameSession.getIncorrectAnswers());

        editor.putFloat("accuracy",
                (float) gameSession.getAccuracy());

        // Save educational analytics
        editor.putInt("hintsUsed",
                gameSession.getHintsUsed());

        editor.putInt("assistedCorrectAnswers",
                gameSession.getAssistedCorrectAnswers());

        editor.putInt("unassistedCorrectAnswers",
                gameSession.getUnassistedCorrectAnswers());

        editor.putFloat("independentRecallRate",
                (float) gameSession.getIndependentRecallRate());

        editor.putInt("missedQuestions",
                gameSession.getMissedQuestions().size());

        // Record session completion time
        editor.putLong("completionTime",
                System.currentTimeMillis());

        // Save changes
        editor.apply();

        Log.i(TAG, "Study session results saved");

    } // End of saveResults()

    // ==================================================
    // CHECK FOR EXISTING RESULTS
    // ==================================================

    public static boolean hasResults(Context context) {

        SharedPreferences preferences =
                context.getSharedPreferences(
                        PREFS_NAME, Context.MODE_PRIVATE);

        return preferences.getBoolean("hasResults", false);

    } // End of hasResults()

    // ==================================================
    // RETRIEVE SAVED RESULTS
    // ==================================================

    public static SharedPreferences loadResults(Context context) {

        return context.getSharedPreferences(
                PREFS_NAME, Context.MODE_PRIVATE);

    } // End of loadResults()

} // End of ResultsManager class