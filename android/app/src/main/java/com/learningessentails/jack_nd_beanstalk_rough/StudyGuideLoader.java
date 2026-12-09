package com.learningessentails.jack_nd_beanstalk_rough;

import android.content.Context;
import android.util.Log;

import org.json.JSONObject;
import org.json.JSONException;

import java.io.InputStream;
import java.io.IOException;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;

public class StudyGuideLoader {

    private static final String TAG = "PocketWatch";

    public static ArrayList<StudyGuide> loadStudyGuides(Context context) {

        ArrayList<StudyGuide> studyGuides = new ArrayList<>();

        try {

            // Locate files inside the assets directory
            String[] files = context.getAssets().list("");

            if (files == null) {
                return studyGuides;
            }

            for (String fileName : files) {

                // Only process JSON files
                if (fileName.endsWith(".json")) {

                    try (InputStream inputStream =
                                 context.getAssets().open(fileName);
                         ByteArrayOutputStream output =
                                 new ByteArrayOutputStream()) {

                        // Read the JSON file
                        byte[] buffer = new byte[4096];
                        int bytesRead;

                        while ((bytesRead = inputStream.read(buffer)) != -1) {
                            output.write(buffer, 0, bytesRead);
                        }

                        String json = new String(
                                output.toByteArray(),
                                StandardCharsets.UTF_8
                        );

                        // Convert text into a JSON object
                        JSONObject jsonObject = new JSONObject(json);

                        // Extract study guide information
                        String title = jsonObject.getString("title");
                        String subject = jsonObject.getString("subject");
                        int chapter = jsonObject.getInt("chapter");

                        // Create a StudyGuide object
                        StudyGuide guide = new StudyGuide(
                                title,
                                subject,
                                chapter,
                                fileName
                        );

                        // Add the guide to our collection
                        studyGuides.add(guide);

                        Log.i(TAG, "Loaded study guide: " + title);

                    } catch (IOException | JSONException e) {

                        Log.e(TAG, "Failed to load: " + fileName, e);
                    }
                }
            }

        } catch (IOException e) {

            Log.e(TAG, "Unable to list study guides", e);
        }

        return studyGuides;
    }
}