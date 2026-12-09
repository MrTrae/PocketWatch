package com.learningessentails.jack_nd_beanstalk_rough;

import org.junit.Test;
import org.junit.Before;

import java.util.ArrayList;

import static org.junit.Assert.*;

public class GameTestSession {

    private GameSession gameSession;

    // Prepare the testing environment
    @Before
    public void setup() {

        ArrayList<Question> testQuestions = new ArrayList<>();

        ArrayList<String> distractors = new ArrayList<>();

        distractors.add("Operating System");
        distractors.add("Database");
        distractors.add("Firewall");

        ArrayList<String> tags = new ArrayList<>();

        tags.add("Ansible");
        tags.add("Automation");

        Question testQuestion = new Question(
                "Ansible",
                "Automation Tool",
                distractors,
                "Used for configuration management",
                "Automation",
                "Easy",
                tags
        );

        testQuestions.add(testQuestion);

        gameSession = new GameSession(testQuestions);

    } // End of setup()

    // TEST 1: Verify starting level
    @Test
    public void testStartingLevel() {

        assertEquals(0, gameSession.getClimbProgress());

    } // End of testStartingLevel()

    // TEST 2: Verify correct answer increases progress
    @Test
    public void testCorrectAnswer() {

        gameSession.submitAnswer("Automation Tool");

        assertEquals(1, gameSession.getClimbProgress());
        assertEquals(1, gameSession.getCorrectAnswers());

    } // End of testCorrectAnswer()

    // TEST 3: Verify incorrect answer decreases progress
    @Test
    public void testIncorrectAnswer() {

        gameSession.submitAnswer("Automation Tool");

        gameSession.nextQuestion();

        gameSession.submitAnswer("Firewall");

        assertEquals(0, gameSession.getClimbProgress());
        assertEquals(1, gameSession.getIncorrectAnswers());

    } // End of testIncorrectAnswer()

    // TEST 4: Verify Jack cannot fall below ground level
    @Test
    public void testMinimumLevel() {

        gameSession.submitAnswer("Database");

        assertEquals(0, gameSession.getClimbProgress());

    } // End of testMinimumLevel()

    // TEST 5: Verify accuracy calculation
    @Test
    public void testAccuracy() {

        gameSession.submitAnswer("Automation Tool");

        gameSession.nextQuestion();

        gameSession.submitAnswer("Firewall");

        assertEquals(50.0, gameSession.getAccuracy(), 0.001);

    } // End of testAccuracy()

    // TEST 6: Verify victory condition
    @Test
    public void testVictoryCondition() {

        for (int i = 0; i < 20; i++) {

            gameSession.submitAnswer("Automation Tool");
            gameSession.nextQuestion();
        }

        assertEquals(20, gameSession.getClimbProgress());
        assertTrue(gameSession.isGameWon());
    } // End of testVictoryCondition()

    // TEST 7: Verify missed question tracking
    @Test
    public void testMissedQuestions() {

        gameSession.submitAnswer("Firewall");

        assertEquals(1, gameSession.getMissedQuestions().size());

        assertEquals("Ansible",
                gameSession.getMissedQuestions().get(0).getTerm());

    } // End of testMissedQuestions()

    // TEST 8: Verify answer choices
    @Test
    public void testAnswerChoices() {

        ArrayList<String> choices = gameSession.getAnswerChoices();

        assertEquals(4, choices.size());

        assertTrue(choices.contains("Automation Tool"));
        assertTrue(choices.contains("Operating System"));
        assertTrue(choices.contains("Database"));
        assertTrue(choices.contains("Firewall"));

    } // End of testAnswerChoices()

    // TEST 9: Verify question bank recycling
    @Test
    public void testQuestionRecycling() {

        gameSession.submitAnswer("Automation Tool");

        gameSession.nextQuestion();

        assertEquals("Ansible",
                gameSession.getCurrentQuestion().getTerm());

    } // End of testQuestionRecycling()
} // End of GameTestSession class