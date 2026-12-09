package com.learningessentails.jack_nd_beanstalk_rough;

public class StudyGuide {

    // Study guide information
    private String title;
    private String subject;
    private int chapter;
    private String fileName;

    // Constructor
    public StudyGuide(String title, String subject,
                      int chapter, String fileName) {

        this.title = title;
        this.subject = subject;
        this.chapter = chapter;
        this.fileName = fileName;
    }

    // Getter methods
    public String getTitle() {
        return title;
    }

    public String getSubject() {
        return subject;
    }

    public int getChapter() {
        return chapter;
    }

    public String getFileName() {
        return fileName;
    }
}