package com.learningessentails.jack_nd_beanstalk_rough;

import android.content.Context;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.InputStream;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;

public class QuestionLoader {

    private static final String TAG = "PocketWatch";

    // Load questions from the selected JSON study guide
    public static ArrayList<Question> loadQuestions(
            Context context, String fileName) {

        ArrayList<Question> questions = new ArrayList<>();

        try {

            // Open the JSON file from the assets directory
            InputStream inputStream =
                    context.getAssets().open(fileName);

            // Read the contents of the JSON file
            StringBuilder builder = new StringBuilder();

            try (BufferedReader reader = new BufferedReader(
                    new InputStreamReader(inputStream,
                            StandardCharsets.UTF_8))) {

                String line;

                while ((line = reader.readLine()) != null) {
                    builder.append(line);
                }
            }

            // Convert the file contents into a JSON object
            JSONObject jsonObject =
                    new JSONObject(builder.toString());

            // Access the vocabulary bank
            JSONArray vocabularyBank =
                    jsonObject.getJSONArray("vocabulary_bank");

            // Process each vocabulary entry
            for (int i = 0; i < vocabularyBank.length(); i++) {

                JSONObject item = vocabularyBank.getJSONObject(i);

                String term = item.getString("term");
                String definition = item.getString("definition");
                String hint = item.optString("hint", "");
                String topic = item.optString("topic", "");
                String difficulty = item.optString("difficulty", "");

                // Extract incorrect answer choices
                ArrayList<String> distractors = new ArrayList<>();

                JSONArray distractorArray =
                        item.getJSONArray("distractors");

                for (int j = 0; j < distractorArray.length(); j++) {

                    distractors.add(distractorArray.getString(j));
                }

                // Extract question tags
                ArrayList<String> tags = new ArrayList<>();

                JSONArray tagArray = item.optJSONArray("tags");

                if (tagArray != null) {

                    for (int j = 0; j < tagArray.length(); j++) {

                        tags.add(tagArray.getString(j));
                    }
                }

                // Create a Question object
                Question question = new Question(
                        term,
                        definition,
                        distractors,
                        hint,
                        topic,
                        difficulty,
                        tags
                );

                // Add the question to our collection
                questions.add(question);

                // Verify question loading through Logcat
                Log.i(TAG, "Loaded question: " + term);

            } // End of vocabulary loop

            Log.i(TAG, "Study guide: " + fileName);
            Log.i(TAG, "Total questions loaded: " + questions.size());

        } catch (Exception e) {

            Log.e(TAG, "Error loading questions: " + fileName, e);

            // Prevent an incomplete question bank from being used
            questions.clear();
        }

        return questions;

    } // End of loadQuestions()

} // End of QuestionLoader class