package com.learningessentails.jack_nd_beanstalk_rough;

import java.util.ArrayList;

public class Question {

    // Question information
    private String term;
    private String definition;
    private ArrayList<String> distractors;
    private String hint;
    private String topic;
    private String difficulty;
    private ArrayList<String> tags;

    // Constructor
    public Question(String term,
                    String definition,
                    ArrayList<String> distractors,
                    String hint,
                    String topic,
                    String difficulty,
                    ArrayList<String> tags) {

        this.term = term;
        this.definition = definition;
        this.distractors = distractors;
        this.hint = hint;
        this.topic = topic;
        this.difficulty = difficulty;
        this.tags = tags;
    }

    // Getter methods
    public String getTerm() {
        return term;
    }

    public String getDefinition() {
        return definition;
    }

    public ArrayList<String> getDistractors() {
        return distractors;
    }

    public String getHint() {
        return hint;
    }

    public String getTopic() {
        return topic;
    }

    public String getDifficulty() {
        return difficulty;
    }

    public ArrayList<String> getTags() {
        return tags;
    }

} // End of Question class
