package com.learningessentails.jack_nd_beanstalk_rough;

import android.os.Bundle;
import androidx.activity.ComponentActivity;
import android.util.Log;
import java.util.ArrayList;
import android.content.Intent;
import android.widget.Button;
import android.content.SharedPreferences;
import android.widget.TextView;

public class MainActivityJava extends ComponentActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // PocketWatch: Jack and the Beanstalk
        // Home screen initialization

        //Display the Pocketwatch Home Screen
        setContentView(R.layout.activity_main);

        // Load available study guides
        ArrayList<StudyGuide> guides =
                StudyGuideLoader.loadStudyGuides(this);

// Display the total number of loaded guides
        Log.i("PocketWatch", "Total study guides loaded: " + guides.size());
        // Connect the Load Study Guide button
        Button loadGuideButton = findViewById(R.id.loadGuideButton);
        /* NEW: Start Game Navigation */

        Button startGameButton = findViewById(R.id.startGameButton);

        startGameButton.setOnClickListener(v -> {

            Intent intent = new Intent(
                    MainActivityJava.this,
                    GameActivity.class
            );

            startActivity(intent);

        }); // End of Start Game Listener


        /* ===== QuestionLoader Testing Area ===== */

// Reserved for testing JSON question loading.
// Chapter 3 successfully loaded 71 questions.
// Navigate to the Study Guide Selection screen
        loadGuideButton.setOnClickListener(view -> {
            Intent intent = new Intent(
                    MainActivityJava.this,
                    GuideActivity.class
            );
            startActivity(intent);
        });

        // Connect Results button
        Button resultsButton = findViewById(R.id.resultsButton);
        // Navigate to the study session results screen
        resultsButton.setOnClickListener(v -> {
            Intent intent = new Intent(
                    MainActivityJava.this,
                    ResultsActivity.class);
            startActivity(intent);
        });

    } // End of onCreate()
    // Restore the selected study guide
    @Override
    protected void onResume() {
        super.onResume();

        TextView selectedGuideText =
                findViewById(R.id.selectedGuide);

        SharedPreferences preferences =
                getSharedPreferences("PocketWatchPrefs", MODE_PRIVATE);

        String savedFileName =
                preferences.getString("lastStudyGuide", "");

        ArrayList<StudyGuide> guides =
                StudyGuideLoader.loadStudyGuides(this);

        selectedGuideText.setText("No Study Guide Selected");

        for (StudyGuide guide : guides) {

            if (guide.getFileName().equals(savedFileName)) {

                selectedGuideText.setText(guide.getTitle());

                Log.i("PocketWatch",
                        "Restored study guide: " + guide.getTitle());

                break;
            }
        }

    } // End of onResume()

    /* End of MainActivityJava class */
}