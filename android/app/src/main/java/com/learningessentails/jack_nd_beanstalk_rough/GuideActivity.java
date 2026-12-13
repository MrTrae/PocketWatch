package com.learningessentails.jack_nd_beanstalk_rough;

import android.os.Bundle;
import android.widget.ListView;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.Toast;
import android.content.SharedPreferences;
import androidx.activity.ComponentActivity;

import java.util.ArrayList;

public class GuideActivity extends ComponentActivity {

    private ArrayList<StudyGuide> studyGuides;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Display the study guide screen
        setContentView(R.layout.activity_guide);

        // Connect Java to XML components
        ListView studyGuideList = findViewById(R.id.studyGuideList);
        Button returnHomeButton = findViewById(R.id.returnHomeButton);

        // Load available study guides
        studyGuides = StudyGuideLoader.loadStudyGuides(this);

        // Create a list of study guide titles
        ArrayList<String> guideTitles = new ArrayList<>();

        for (StudyGuide guide : studyGuides) {
            guideTitles.add(guide.getTitle());
        }

        // Connect titles to the custom PocketWatch list layout
        ArrayAdapter<String> adapter = new ArrayAdapter<>(
                this,
                R.layout.study_guide_item,
                R.id.studyGuideTitle,
                guideTitles
        );

        studyGuideList.setAdapter(adapter);

        // Detect study guide selection
        studyGuideList.setOnItemClickListener(
                (parent, view, position, id) -> {

                    // Identify the selected study guide
                    StudyGuide selectedGuide = studyGuides.get(position);

                    // Access PocketWatch preferences
                    SharedPreferences preferences =
                            getSharedPreferences(
                                    "PocketWatchPrefs",
                                    MODE_PRIVATE
                            );

                    // Save the selected study guide
                    preferences.edit()
                            .putString(
                                    "lastStudyGuide",
                                    selectedGuide.getFileName()
                            )
                            .apply();

                    // Confirm the user's selection
                    Toast.makeText(
                            this,
                            "Selected: " + selectedGuide.getTitle(),
                            Toast.LENGTH_SHORT
                    ).show();

                    // Return to the Home screen
                    finish();
                }
        );

        // Return to the Home screen
        returnHomeButton.setOnClickListener(view -> finish());
    }
}